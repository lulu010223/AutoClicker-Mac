# main.py
import tkinter as tk
from datetime import datetime, timedelta, timezone
import time, requests, threading
import Quartz.CoreGraphics as CG
from pynput import mouse
from email.utils import parsedate_to_datetime
from zoneinfo import ZoneInfo
from urllib.parse import urlparse

import ui  # ← 화면 구성은 ui.py로 분리

# -------- 컨트롤러(로직) --------
class AppController:
    def __init__(self, root):
        self.root = root
        self.current_basis_tz = None  # None이면 로컬
        self.listener = None
        # build UI
        self.widgets = ui.build_ui(root, self)
        # 단축 접근자
        self.w = self.widgets

    # Quartz 클릭
    @staticmethod
    def click(x, y):
        event_down = CG.CGEventCreateMouseEvent(None, CG.kCGEventLeftMouseDown, (x, y), CG.kCGMouseButtonLeft)
        event_up   = CG.CGEventCreateMouseEvent(None, CG.kCGEventLeftMouseUp,   (x, y), CG.kCGMouseButtonLeft)
        CG.CGEventPost(CG.kCGHIDEventTap, event_down)
        CG.CGEventPost(CG.kCGHIDEventTap, event_up)

    # URL 정규화
    @staticmethod
    def normalize_url(raw: str) -> str:
        raw = (raw or "").strip()
        if not raw: return ""
        if not raw.startswith(("http://", "https://")):
            return "https://" + raw
        return raw

    # worldtimeapi 같은 JSON 케이스 파싱(옵션)
    @staticmethod
    def try_parse_worldtimeapi(resp):
        try:
            data = resp.json()
            dt_str = data.get("datetime")
            tz_str = data.get("timezone")
            if not dt_str:
                return None, None
            dt = datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
            tz = ZoneInfo(tz_str) if tz_str else (dt.tzinfo or timezone.utc)
            return dt.astimezone(timezone.utc), tz
        except Exception:
            return None, None

    # 서버 시간과 타임존 결정
    def fetch_server_time_and_tz(self, url: str):
        url = self.normalize_url(url)
        if not url:
            raise ValueError("URL이 비어있습니다.")
        sess = requests.Session()

        def _request(method: str):
            resp = sess.request(method, url, timeout=5, allow_redirects=True)
            date_str = resp.headers.get("Date")
            if date_str:
                server_utc = parsedate_to_datetime(date_str)  # aware UTC
                return server_utc, timezone.utc
            dt_utc, tz = self.try_parse_worldtimeapi(resp)
            if dt_utc and tz:
                return dt_utc, tz
            raise ValueError("서버 시간 정보를 찾을 수 없습니다. (Date 헤더/JSON 없음)")

        try:
            return _request("HEAD")
        except Exception:
            return _request("GET")

    # [버튼] 시간 불러오기: 3가지 케이스 + 기준 타임존 세팅
    def fetch_time_button(self):
        url = self.w["entry_url"].get().strip()
        if not url:
            local_now = datetime.now().astimezone()
            self.current_basis_tz = local_now.tzinfo
            self.w["server_time_label"].config(text=f"로컬시간({self.current_basis_tz}): {local_now.strftime('%Y-%m-%d %H:%M:%S')}")
            return
        try:
            server_dt_utc, tz = self.fetch_server_time_and_tz(url)
            self.current_basis_tz = tz
            now_in_basis = datetime.now(tz)
            host = urlparse(self.normalize_url(url)).netloc or "URL"
            self.w["server_time_label"].config(text=f"서버시간[{host}] : ({tz}){now_in_basis.strftime('%Y-%m-%d %H:%M:%S')}")
            return
        except Exception as e:
            print("⚠️서버시간 가져오기 실패\n(유효한 url을 입력해주세요.)\n",e)
            self.w["server_time_label"].config(text=f"⚠️서버시간 가져오기 실패\n(유효한 url을 입력해주세요.)")

    # 클릭 예약
    def start_clicking(self):
        try:
            tz = self.current_basis_tz or datetime.now().astimezone().tzinfo
            y  = int(self.w["entry_year"].get()); m = int(self.w["entry_month"].get())
            d  = int(self.w["entry_day"].get())
            hh = int(self.w["entry_hour"].get()); mm = int(self.w["entry_minute"].get())
            ss = int(self.w["entry_second"].get()); ms = int(self.w["entry_millisecond"].get() or 0)
            scheduled = datetime(y, m, d, hh, mm, ss, ms * 1000, tzinfo=tz)

            x = int(self.w["entry_x"].get()); yv = int(self.w["entry_y"].get())
            cnt = int(self.w["entry_count"].get())

            self.w["status_label"].config(text=f"예약 대기 중... (기준: {tz})")
            self.root.update()

            def worker():
                # 1) 현재 기준시각에서 목표까지 남은 시간(ns) 기반으로 단계적 대기
                def now_ns():
                    return time.perf_counter_ns()

                # 목표 절대 시각(ns): 현재 기준시각 → perf_counter_ns 축으로 변환
                # (tz 기준 시각 차이를 perf_counter_ns에 맵핑)
                delta_s = (scheduled - datetime.now(tz)).total_seconds()
                target_ns = now_ns() + int(delta_s * 1_000_000_000)

                while True:
                    remain_ns = target_ns - now_ns()
                    if remain_ns <= 0:
                        break
                    # 멀 때는 크게, 가까우면 촘촘히
                    if remain_ns > 1_000_000:      # > 1 ms
                        time.sleep(min(0.2, remain_ns / 1_000_000_000))  # 최대 200ms
                    elif remain_ns > 100_000:      # 0.1~1.0 ms
                        # 아주 짧은 sleep은 의미가 적어 skip (가벼운 스핀)
                        pass
                    else:
                        # < 0.1 ms: 타이트 스핀
                        pass

                actual_start = datetime.now(tz)

                # 2) 클릭 루프
                # 간격이 매우 중요하면 interval_ms를 파라미터로 받아 일정 간격으로 스케줄링
                # 일단 현재 코드와 유사하게 짧은 지연만 둠
                t0 = time.perf_counter()
                for _ in range(cnt):
                    self.click(x, yv)
                    # 너무 짧은 간격(<= 5ms)은 OS/Quartz/파이썬 오버헤드로 흔들릴 수 있음
                    time.sleep(0.005)  # 필요에 따라 0.005~0.015 사이에서 조정
                dur = time.perf_counter() - t0

                # UI 업데이트는 메인스레드에서
                self.root.after(0, lambda: self.w["status_label"].config(
                    text=f"{cnt}회 클릭 완료!\n소요 시간: {dur:.4f}초"))

            threading.Thread(target=worker, daemon=True).start()

        except Exception as e:
            self.w["status_label"].config(text=f"오류 발생: {e}")

    # 우클릭 좌표 등록
    def on_click(self, x, y, button, pressed):
        if pressed and button == mouse.Button.right:
            x = round(x); y = round(y)
            self.w["entry_x"].delete(0, tk.END); self.w["entry_x"].insert(0, str(x))
            self.w["entry_y"].delete(0, tk.END); self.w["entry_y"].insert(0, str(y))
            self.w["status_label"].config(text=f"우클릭 감지: ({x}, {y}) 등록 완료!")

    def start_listening(self):
        if hasattr(self, "listener") and self.listener:
            self.listener.stop()
        self.w["entry_x"].delete(0, tk.END)
        self.w["entry_y"].delete(0, tk.END)
        self.w["status_label"].config(text="우클릭으로 좌표를 등록하세요!")
        self.listener = mouse.Listener(on_click=self.on_click)
        self.listener.start()

# -------- 진입점 --------
if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    root.deiconify()
    root.title("AutoClicker for macOS")
    root.geometry("380x600")

    app = AppController(root)
    root.mainloop()