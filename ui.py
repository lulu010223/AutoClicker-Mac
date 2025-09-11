# ui.py
import tkinter as tk

def build_ui(root, controller):
        # --- 포커스 해제 핸들러들 ---
    def defocus_event(_evt=None):
        # 루트로 포커스 이동 → Entry 캐럿(커서) 사라짐
        root.focus_set()

    def maybe_defocus_on_click(evt):
        # Entry 이외를 클릭하면 포커스 해제
        if not isinstance(evt.widget, tk.Entry):
            root.focus_set()

    # 라벨/프레임 등 빈 공간 클릭 시에도 포커스 해제되도록 전역 바인딩
    root.bind_all("<Button-1>", maybe_defocus_on_click, add="+")

    """모든 위젯을 만들고 controller의 핸들러에 연결한다.
    반환값: 위젯 dict (controller가 나중에 접근/업데이트할 수 있게)
    """
    widgets = {}

    # 상단: URL 입력 + 버튼
    server_time_label = tk.Label(root, text="서버/로컬 시간: (미확인)")
    server_time_label.pack(pady=(15,5))
    
    url_des = tk.Label(root, text="🔽 url을 입력하세요")
    url_des.pack(pady=(5, 0))

    url_frame = tk.Frame(root)
    url_frame.pack(pady=5, anchor="center")  # 가로 중앙

    entry_url = tk.Entry(url_frame, width=20)
    entry_url.pack(side=tk.LEFT, pady=(5, 0))

    btn_fetch = tk.Button(url_frame, text="서버 시간 불러오기",
                          command=controller.fetch_time_button)
    btn_fetch.pack(side=tk.LEFT)


    # # 예약 시간 입력 (가로)
    # tk.Label(root, text="예약 시간 입력 (년-월-일 시:분:초:밀리초)").pack(pady=(15,2))

    # frame_date = tk.Frame(root)
    # frame_date.pack(pady=(15,0), anchor="center")

    # entry_year = tk.Entry(frame_date, width=5); entry_year.pack(side="left")
    # tk.Label(frame_date, text="년").pack(side="left", padx=(0,2))
    # entry_month = tk.Entry(frame_date, width=5); entry_month.pack(side="left")
    # tk.Label(frame_date, text="월").pack(side="left", padx=(0,2))
    # entry_day = tk.Entry(frame_date, width=5); entry_day.pack(side="left")
    # tk.Label(frame_date, text="일").pack(side="left", padx=(0,2))

    # frame_time = tk.Frame(root)
    # frame_time.pack(pady=(0,10), anchor="center")

    # entry_hour = tk.Entry(frame_time, width=3); entry_hour.pack(side="left")
    # tk.Label(frame_time, text="시").pack(side="left", padx=(0,2))
    # entry_minute = tk.Entry(frame_time, width=3); entry_minute.pack(side="left")
    # tk.Label(frame_time, text="분").pack(side="left", padx=(0,2))
    # entry_second = tk.Entry(frame_time, width=3); entry_second.pack(side="left")
    # tk.Label(frame_time, text="초").pack(side="left", padx=(0,2))
    # entry_millisecond = tk.Entry(frame_time, width=3); entry_millisecond.pack(side="left")
    # tk.Label(frame_time, text="ms").pack(side="left", padx=(0,2))


    # --- 예약 시간 입력 (검증 포함) ---

    # 공용 에러 메시지
    ERROR_MSG = "⚠️유효한 숫자를 입력해주세요."

    def make_validator(digits_only=False, min_val=None, max_val=None):
        def _validate(P):
            # 빈칸은 입력 중으로 간주(허용) — 메시지는 지움
            if P == "":
                status_label.config(text="")
                return True

            # 숫자만 허용
            if digits_only and not P.isdigit():
                status_label.config(text=ERROR_MSG)
                return False

            if P.isdigit():
                v = int(P)
                if (min_val is not None and v < min_val) or (max_val is not None and v > max_val):
                    status_label.config(text=ERROR_MSG)
                    return False
                # 정상 입력
                status_label.config(text="")
                return True

            status_label.config(text=ERROR_MSG)
            return False
        # validatecommand용 튜플 반환
        return (root.register(_validate), "%P")

    tk.Label(root, text="예약 시간 입력\n(년-월-일 시:분:초:밀리초)").pack(pady=(20,2))

    # 날짜 줄 (년-월-일) — 숫자만
    frame_date = tk.Frame(root); frame_date.pack(pady=(8,0), anchor="center")

    vc_year  = make_validator(digits_only=True)                       # 제한 없음(숫자만)
    vc_month = make_validator(digits_only=True, min_val=1, max_val=12)                       # (원하면 min/max 추가 가능)
    vc_day   = make_validator(digits_only=True, min_val=1, max_val=31)

    entry_year = tk.Entry(frame_date, width=5, validate="key", validatecommand=vc_year)
    entry_year.pack(side="left")
    tk.Label(frame_date, text="년").pack(side="left", padx=(0,2))

    entry_month = tk.Entry(frame_date, width=5, validate="key", validatecommand=vc_month)
    entry_month.pack(side="left")
    tk.Label(frame_date, text="월").pack(side="left", padx=(0,2))

    entry_day = tk.Entry(frame_date, width=5, validate="key", validatecommand=vc_day)
    entry_day.pack(side="left")
    tk.Label(frame_date, text="일").pack(side="left", padx=(0,2))

    # 시간 줄 (시:분:초:ms) — 요청 범위로 제한
    frame_time = tk.Frame(root); frame_time.pack(pady=(0,10), anchor="center")

    vc_hour = make_validator(digits_only=True, min_val=0, max_val=23)
    vc_min  = make_validator(digits_only=True, min_val=0, max_val=59)
    vc_sec  = make_validator(digits_only=True, min_val=0, max_val=59)
    vc_ms   = make_validator(digits_only=True, min_val=0, max_val=999)

    entry_hour = tk.Entry(frame_time, width=3, validate="key", validatecommand=vc_hour)
    entry_hour.pack(side="left")
    tk.Label(frame_time, text="시").pack(side="left", padx=(0,2))

    entry_minute = tk.Entry(frame_time, width=3, validate="key", validatecommand=vc_min)
    entry_minute.pack(side="left")
    tk.Label(frame_time, text="분").pack(side="left", padx=(0,2))

    entry_second = tk.Entry(frame_time, width=3, validate="key", validatecommand=vc_sec)
    entry_second.pack(side="left")
    tk.Label(frame_time, text="초").pack(side="left", padx=(0,2))

    entry_millisecond = tk.Entry(frame_time, width=3, validate="key", validatecommand=vc_ms)
    entry_millisecond.pack(side="left")
    tk.Label(frame_time, text="ms").pack(side="left", padx=(0,2))

    # 좌표/횟수

    coords_frame = tk.Frame(root)
    coords_frame.pack()
    
    ## X좌표
    tk.Label(coords_frame,text="X좌표").grid(row=0, column=0, padx=(0,3), pady=(10,0))
    entry_x = tk.Entry(coords_frame, width=8)
    entry_x.grid(row=1, column=0, padx=(0,3), pady=(0,10))

    ## Y좌표
    tk.Label(coords_frame,text="Y좌표").grid(row=0, column=1, padx=(3,0), pady=(10,0))
    entry_y = tk.Entry(coords_frame, width=8)
    entry_y.grid(row=1, column=1, padx=(3,0), pady=(0,10))

    tk.Button(root, text="우클릭으로 좌표 등록", command=controller.start_listening).pack(pady=(2,15))

    tk.Label(root, text="클릭 횟수").pack(pady=(15,2)); entry_count = tk.Entry(root); entry_count.pack(pady=(2,30))

    # 시작 버튼
    tk.Button(root, text="클릭 예약 시작",
              command=controller.start_clicking).pack(pady=(0, 10))

    status_label = tk.Label(root, text="")
    status_label.pack(pady=10)

    footer_frame = tk.Frame(root)
    footer_frame.pack(side="bottom", fill="x")  # 항상 하단에 붙도록 설정

    footer_label = tk.Label(footer_frame, text="© lulu", font=("Helvetica", 10), fg="#A4A4A4")
    footer_label.pack(pady=(0,15))

    # 가이드 버튼(선택): 최초 100ms 후 비모달 팝업
    def show_guide():
        g = tk.Toplevel(root)
        g.title("사용 가이드")
        g.geometry("450x270")
        g.resizable(False, False)

        msg = (
        "1) URL을 입력한 후 '시간 불러오기'를 눌러 서버 시간을 확인하세요.\n"
        "   - URL이 비어있으면 사용 중인 기기의 시간을 기준으로 작동합니다.\n"
        "2) 예약할 시간을 입력하세요 (년-월-일 시:분:초:밀리초).\n"
        "   - ex. 2025년 5월 5일 5시 15분 15초 500ms\n"
        "3) 우클릭으로 클릭할 좌표를 등록하세요.\n"
        "4) 클릭할 횟수를 입력하고 '클릭 예약 시작'을 누르세요.\n\n"
        "⚠️ 클릭이 안 될 경우\n"
        "설정 -> 개인정보 보호 및 보안 -> 손쉬운 사용 -> AutoClicker 활성화"
        )
        tk.Label(g, text="🎯 AutoClicker 사용 가이드", font=("Helvetica", 15, "bold")).pack(pady=(15,0))
        tk.Label(g, text=msg, justify="left", wraplength=480).pack(padx=10, pady=(10,10))
        tk.Button(g, text="닫기", command=g.destroy).pack(pady=10)

    root.after(100, show_guide)

    # --- 모든 Entry에 Enter/ESC 누르면 포커스 해제 ---
    all_entries = [
        entry_url,
        entry_year, entry_month, entry_day,
        entry_hour, entry_minute, entry_second, entry_millisecond,
        entry_x, entry_y, entry_count
    ]
    for e in all_entries:
        e.bind("<Return>",    defocus_event)
        e.bind("<KP_Enter>",  defocus_event)  # 넘패드 엔터
        e.bind("<Escape>",    defocus_event)
        e.bind("<FocusOut>",  lambda _e=None: status_label.config(text=""))  # 포커스 벗어나면 에러메시지 정리(선택)

    # controller가 접근할 위젯 참조 전달
    widgets.update(dict(
        entry_url=entry_url,
        server_time_label=server_time_label,
        entry_year=entry_year,
        entry_month=entry_month,
        entry_day=entry_day,
        entry_hour=entry_hour,
        entry_minute=entry_minute,
        entry_second=entry_second,
        entry_millisecond=entry_millisecond,
        entry_x=entry_x,
        entry_y=entry_y,
        entry_count=entry_count,
        status_label=status_label,
    ))
    return widgets