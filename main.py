import tkinter as tk
from datetime import datetime, timedelta, timezone
import time, json, requests
import Quartz.CoreGraphics as CG
from pynput import mouse
from email.utils import parsedate_to_datetime
from zoneinfo import ZoneInfo
from urllib.parse import urlparse

# ---- 전역: 예약 기준 타임존 (None = 로컬) ----
current_basis_tz = None  # type: datetime.tzinfo | None

# 먼저 Tk를 초기화
root = tk.Tk()
root.withdraw()

# 클릭 함수 (Quartz)
def click(x, y):
    event_down = CG.CGEventCreateMouseEvent(None, CG.kCGEventLeftMouseDown, (x, y), CG.kCGMouseButtonLeft)
    event_up = CG.CGEventCreateMouseEvent(None, CG.kCGEventLeftMouseUp, (x, y), CG.kCGMouseButtonLeft)
    CG.CGEventPost(CG.kCGHIDEventTap, event_down)
    CG.CGEventPost(CG.kCGHIDEventTap, event_up)

# URL 정규화
def normalize_url(raw: str) -> str:
    raw = (raw or "").strip()
    if not raw:
        return ""
    if not raw.startswith(("http://", "https://")):
        return "https://" + raw
    return raw

# (옵션) worldtimeapi 같은 JSON 응답에서 timezone/datetime 파싱
def try_parse_worldtimeapi(resp) -> tuple[datetime | None, timezone | ZoneInfo | None]:
    try:
        data = resp.json()
        # 기대 키: "datetime" (ISO 8601), "timezone" (예: "Asia/Seoul")
        dt_str = data.get("datetime")
        tz_str = data.get("timezone")
        if not dt_str:
            return None, None
        # ISO8601 → aware
        dt = datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
        tz = ZoneInfo(tz_str) if tz_str else dt.tzinfo
        if tz is None:
            tz = timezone.utc
        return dt.astimezone(timezone.utc), tz  # UTC 기준값, 그리고 원래 타임존
    except Exception:
        return None, None

# 서버 시간과 타임존 결정:
#  1) Date 헤더 있으면 => UTC 기준
#  2) JSON(timezone) 있으면 => 해당 타임존
#  실패하면 예외
def fetch_server_time_and_tz(url: str) -> tuple[datetime, timezone | ZoneInfo]:
    url = normalize_url(url)
    if not url:
        raise ValueError("URL이 비어있습니다.")
    sess = requests.Session()

    def _request(method: str):
        resp = sess.request(method, url, timeout=5, allow_redirects=True)
        # 우선 Date 헤더 시도 (RFC상 항상 GMT/UTC)
        date_str = resp.headers.get("Date")
        if date_str:
            server_utc = parsedate_to_datetime(date_str)  # aware UTC
            return server_utc, timezone.utc

        # Date가 없으면 JSON 시도(예: worldtimeapi.org)
        dt_utc, tz = try_parse_worldtimeapi(resp)
        if dt_utc and tz:
            return dt_utc, tz

        raise ValueError("서버 시간 정보를 찾을 수 없습니다. (Date 헤더/JSON 없음)")

    try:
        return _request("HEAD")
    except Exception:
        return _request("GET")

# ---- 클릭 실행 (예약 입력을 current_basis_tz 기준으로 해석) ----
def start_clicking():
    global current_basis_tz
    try:
        # 예약 기준 타임존 결정: 설정되어 있지 않으면 로컬
        basis_tz = current_basis_tz or datetime.now().astimezone().tzinfo

        # 입력값을 '기준 타임존'으로 해석하는 aware datetime 구성
        year = int(entry_year.get()); month = int(entry_month.get()); day = int(entry_day.get())
        hour = int(entry_hour.get()); minute = int(entry_minute.get()); second = int(entry_second.get())
        millisecond = int(entry_millisecond.get() or 0)
        scheduled_time = datetime(year, month, day, hour, minute, second, millisecond * 1000, tzinfo=basis_tz)

        x = int(entry_x.get()); y = int(entry_y.get()); count = int(entry_count.get())

        status_label.config(text=f"예약 대기 중... (기준: {basis_tz})")
        root.update()

        # 같은 기준 타임존의 '현재시각'과 비교
        while datetime.now(basis_tz) < scheduled_time:
            time.sleep(0.005)

        actual_start_time = datetime.now(basis_tz)
        start_perf = time.perf_counter()
        for _ in range(count):
            click(x, y); time.sleep(0.025)
        duration = time.perf_counter() - start_perf

        status_label.config(
            text=f"{count}회 클릭 완료!\n소요 시간: {duration:.4f}초\n실제 시작({basis_tz}): {actual_start_time.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]}"
        )
    except Exception as e:
        status_label.config(text=f"오류 발생: {e}")

# ---- 우클릭 좌표 등록 ----
def on_click(x, y, button, pressed):
    if pressed and button == mouse.Button.right:
        x = round(x); y = round(y)
        entry_x.delete(0, tk.END); entry_x.insert(0, str(x))
        entry_y.delete(0, tk.END); entry_y.insert(0, str(y))
        status_label.config(text=f"우클릭 감지: ({x}, {y}) 등록 완료!")

listener = None
def start_listening():
    global listener
    if listener: listener.stop()
    entry_x.delete(0, tk.END); entry_y.delete(0, tk.END)
    status_label.config(text="우클릭으로 좌표를 등록하세요!")
    listener = mouse.Listener(on_click=on_click); listener.start()

# ---- 시간 불러오기 (3가지 경우) + 기준 타임존 설정 ----
def fetch_time_button():
    global current_basis_tz
    raw = entry_url.get().strip()

    if not raw:
        # (3) URL 미입력 → 로컬 시간 + 기준: 로컬
        local_now = datetime.now().astimezone()
        current_basis_tz = local_now.tzinfo
        server_time_label.config(text=f"로컬시간({current_basis_tz}): {local_now.strftime('%Y-%m-%d %H:%M:%S')}")
        basis_label.config(text=f"기준: {current_basis_tz}")
        return

    # (1) URL 입력 → 서버시간 시도, (2) 실패 시 실패 메시지
    try:
        server_dt_utc, tz = fetch_server_time_and_tz(raw)  # tz: UTC 또는 Asia/Seoul 등
        # 보여줄 때는 '기준 타임존'의 현재 시각을 표시 (예약 기준과 일치)
        current_basis_tz = tz
        now_in_basis = datetime.now(tz)
        host = urlparse(normalize_url(raw)).netloc or "URL"
        server_time_label.config(text=f"서버시간[{host}] 기준({tz}): {now_in_basis.strftime('%Y-%m-%d %H:%M:%S')}")
        basis_label.config(text=f"기준: {tz}")
    except Exception as e:
        print("⚠️서버시간 가져오기 실패\n(유효한 url을 입력해주세요.)")
        server_time_label.config(text=f"⚠️서버시간 가져오기 실패\n(유효한 url을 입력해주세요.)")
        # 기준은 변경하지 않음 (직전 기준 유지). 처음이라면 로컬 기준일 가능성 높음.

# ---------------- GUI ----------------
root.deiconify()
root.title("AutoClicker for macOS")
root.geometry("650x680")

# URL 입력 + 시간 불러오기
url_des = tk.Label(root, text="🔽 URL을 입력하세요").pack(pady=(20,2))

url_frame = tk.Frame(root)
url_frame.pack(pady=5, anchor="center")

entry_url = tk.Entry(url_frame, width=40)
entry_url.pack(side=tk.LEFT, pady=(5,0))

tk.Button(url_frame, text="시간 불러오기", command=fetch_time_button).pack(side=tk.LEFT)

server_time_label = tk.Label(root, text="서버/로컬 시간: (미확인)"); server_time_label.pack(pady=(2,15))

# 예약 시간 입력 (가로)
tk.Label(root, text="예약 시간 입력 (년-월-일 시:분:초:밀리초)").pack(pady=(15,2))
frame_time = tk.Frame(root); frame_time.pack(pady=(15,5),anchor="center")
labels = ["년", "월", "일", "시", "분", "초", "ms"]; entries = []
for t in labels:
    e = tk.Entry(frame_time, width=5); e.pack(side="left", padx=2, pady=(0,13)); entries.append(e)
    tk.Label(frame_time, text=t).pack(side="left", padx=4, pady=(0,15))
entry_year, entry_month, entry_day, entry_hour, entry_minute, entry_second, entry_millisecond = entries

# 좌표/횟수
tk.Label(text="X좌표                   Y좌표").pack(pady=(15,2))

coords_frame = tk.Frame(root)
coords_frame.pack(pady=5, anchor='center')

tk.Label(coords_frame).pack(side=tk.LEFT, padx=(0, 4))
entry_x = tk.Entry(coords_frame, width=8)
entry_x.pack(side=tk.LEFT, padx=(0, 10))

tk.Label(coords_frame).pack(side=tk.LEFT, padx=(0, 4))
entry_y = tk.Entry(coords_frame, width=8)
entry_y.pack(side=tk.LEFT, padx=(0, 10))

tk.Button(root, text="우클릭으로 좌표 등록", command=start_listening).pack(pady=(2,15))

tk.Label(root, text="클릭 횟수").pack(pady=(15,2)); entry_count = tk.Entry(root); entry_count.pack(pady=(2,30))

# 시작 버튼
tk.Button(root, text="클릭 예약 시작", command=start_clicking).pack(pady=16)

status_label = tk.Label(root, text=""); status_label.pack(pady=14)
footer_label = tk.Label(root, text="made by lulu", font=("Helvetica", 15), fg="#A4A4A4"); footer_label.pack(pady=6)

# 가이드 팝업
def show_guide():
    g = tk.Toplevel(root); g.title("사용 가이드"); g.geometry("480x250"); g.resizable(False, False)
    tk.Label(g, text=(
        "🎯 AutoClicker 사용 가이드\n\n"
        "1) '시간 불러오기'를 눌러 기준 타임존을 설정하세요.\n"
        "   - URL이 비어있으면 로컬 타임존이 기준이 됩니다.\n"
        "   - HTTP Date가 있는 서버는 UTC 기준이 됩니다.\n"
        "   - worldtimeapi.org처럼 timezone을 주는 URL은 그 타임존이 기준이 됩니다.\n"
        "2) 예약 시간은 위 '기준' 라벨의 타임존 기준으로 입력하세요.\n"
        "3) 우클릭으로 좌표 등록 → 클릭 횟수 입력 → '클릭 예약 시작'\n\n"
        "⚠️ 오토클릭이 정상적으로 작동하지 않을 시 *손쉬운 사용 권한*을 확인하세요."
    ), justify="left", wraplength=480).pack(padx=10, pady=12)
    tk.Button(g, text="닫기", command=g.destroy).pack(pady=10)

root.after(100, show_guide)
root.mainloop()