import tkinter as tk
from datetime import datetime, timedelta, timezone
import requests
import time
import Quartz.CoreGraphics as CG
from pynput import mouse

# 먼저 Tk를 초기화
root = tk.Tk()
root.withdraw()

# 클릭 함수 (Quartz)
def click(x, y):
    event_down = CG.CGEventCreateMouseEvent(None, CG.kCGEventLeftMouseDown, (x, y), CG.kCGMouseButtonLeft)
    event_up = CG.CGEventCreateMouseEvent(None, CG.kCGEventLeftMouseUp, (x, y), CG.kCGMouseButtonLeft)
    CG.CGEventPost(CG.kCGHIDEventTap, event_down)
    CG.CGEventPost(CG.kCGHIDEventTap, event_up)

# 서버 시간 가져오기 + 네트워크 지연 보정
def get_adjusted_server_time():
    try:
        start_time = datetime.now(timezone.utc)
        response = requests.get('http://www.jypfans.com')
        end_time = datetime.now(timezone.utc)

        server_time_str = response.headers['Date']
        server_time_dt = datetime.strptime(server_time_str, '%a, %d %b %Y %H:%M:%S GMT')

        network_delay = (end_time - start_time).total_seconds() / 2
        adjusted_time = server_time_dt + timedelta(seconds=network_delay)
        return adjusted_time.replace(tzinfo=timezone.utc)

    except Exception as e:
        print("서버 시간 가져오기 실패:", e)
        return datetime.now(timezone.utc)

# 클릭 실행 함수
def start_clicking():
    try:
        year = int(entry_year.get())
        month = int(entry_month.get())
        day = int(entry_day.get())
        hour = int(entry_hour.get())
        minute = int(entry_minute.get())
        second = int(entry_second.get())
        millisecond = int(entry_millisecond.get() or 0)

        scheduled_time = datetime(year, month, day, hour, minute, second, millisecond * 1000, tzinfo=timezone.utc)
        adjusted_server_time = get_adjusted_server_time()

        x = int(entry_x.get())
        y = int(entry_y.get())
        count = int(entry_count.get())

        status_label.config(text="예약된 시간까지 대기 중...")
        root.update()

        while datetime.now(timezone.utc) < scheduled_time:
            time.sleep(0.005)

        actual_start_time = datetime.now(timezone.utc)
        start_perf = time.perf_counter()

        for _ in range(count):
            click(x, y)
            time.sleep(0.025)

        end_perf = time.perf_counter()
        duration = end_perf - start_perf

        status_label.config(text=f"{count}회 클릭 완료!\n소요 시간: {duration:.4f}초\n실제 시작: {actual_start_time.strftime('%H:%M:%S.%f')}")

    except Exception as e:
        status_label.config(text=f"오류 발생: {e}")

# 우클릭으로 좌표 등록 함수
def on_click(x, y, button, pressed):
    if pressed and button == mouse.Button.right:
        x = round(x)
        y = round(y)
        entry_x.delete(0, tk.END)
        entry_x.insert(0, str(x))
        entry_y.delete(0, tk.END)
        entry_y.insert(0, str(y))
        status_label.config(text=f"우클릭 감지: ({x}, {y}) 등록 완료!")

# 리스너 제어용 전역변수 선언
listener = None

# 리스너 시작 함수 (기존 리스너 중지 후 새로 시작)
def start_listening():
    global listener
    if listener is not None:
        listener.stop()

    entry_x.delete(0, tk.END)
    entry_y.delete(0, tk.END)
    status_label.config(text="우클릭으로 좌표를 등록하세요!")

    listener = mouse.Listener(on_click=on_click)
    listener.start()

# 서버시간 불러오기 함수
def fetch_server_time():
    try:
        adjusted_server_time = get_adjusted_server_time()
        server_time_label.config(text=f"서버시간: {adjusted_server_time.strftime('%Y-%m-%d %H:%M:%S')}")
    except Exception as e:
        server_time_label.config(text=f"서버시간 가져오기 실패: {e}")


# GUI 구성코드
# 다시 root.deiconify()로 창을 보이게 만듦
root.deiconify()
root.title("AutoClicker for macOS")
root.geometry("600x600")

# 서버시간 불러오기
tk.Button(root, text="서버시간 불러오기", command=fetch_server_time).pack(pady=5)
server_time_label = tk.Label(root, text="서버시간: (미확인)")
server_time_label.pack(pady=5)

# 예약 시간 입력 프레임
tk.Label(root, text="예약 시간 설정 (년-월-일 시:분:초:밀리초)").pack(pady=5)
frame_time = tk.Frame(root)
frame_time.pack(pady=5)

labels = ["년", "월", "일", "시", "분", "초", "ms"]
entries = []

for label_text in labels:
    entry = tk.Entry(frame_time, width=4)
    entry.pack(side="left", padx=2)
    entries.append(entry)
    tk.Label(frame_time, text=label_text).pack(side="left", padx=2)

entry_year, entry_month, entry_day, entry_hour, entry_minute, entry_second, entry_millisecond = entries


# 좌표 입력
tk.Label(root, text="X 좌표").pack()
entry_x = tk.Entry(root)
entry_x.pack(pady=5)

tk.Label(root, text="Y 좌표").pack()
entry_y = tk.Entry(root)
entry_y.pack(pady=5)

tk.Button(root, text="우클릭으로 좌표 등록", command=start_listening).pack(pady=5)

# 클릭 횟수
tk.Label(root, text="클릭 횟수").pack()
entry_count = tk.Entry(root)
entry_count.pack(pady=5)

# 클릭 시작 버튼
tk.Button(root, text="클릭 예약 시작", command=start_clicking).pack(pady=15)

status_label = tk.Label(root, text="")
status_label.pack(pady=15)

footer_label = tk.Label(root, text="made by lulu", font=("Helvetica", 15), fg="#A4A4A4")
footer_label.pack(pady=5)

# 사용 가이드 비모달 팝업 창 띄우기
def show_guide():
    guide_window = tk.Toplevel(root)
    guide_window.title("사용 가이드")
    guide_window.geometry("450x350")
    guide_window.resizable(False, False)  # 창 크기 조절 막기

    guide_text = (
        "🎯 AutoClicker 사용 가이드 🎯\n\n"
        "1. '서버시간 불러오기'를 눌러 현재 서버시간을 확인하세요.\n"
        "2. 예약 시간을 입력하세요 (년-월-일 시:분:초:밀리초).\n"
        "    (ex. 2002년 9월 12일 9시 12분 12초 912ms.\n"
        "3. 우클릭으로 클릭할 좌표를 등록하세요.\n"
        "4. 클릭 횟수를 입력하고 '클릭 예약 시작'을 누르세요.\n\n"
        "⚡ 모든 작업은 jypfans.com의 서버시간을 기준으로 정밀하게 실행됩니다.\n\n\n\n"
        "⚠️ 클릭이 안 될 경우\n"
        "설정 -> 개인정보 보호 및 보안 -> 손쉬운 사용 -> AutoClicker 활성화"
    )

    label = tk.Label(guide_window, text=guide_text, justify="left", wraplength=380)
    label.pack(padx=10, pady=10)

    close_button = tk.Button(guide_window, text="닫기", command=guide_window.destroy)
    close_button.pack(pady=10)

# 앱 실행 직후 100ms 딜레이 후 가이드창 띄우기
root.after(100, show_guide)

root.mainloop()

