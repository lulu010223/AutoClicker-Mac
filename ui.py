# ui.py
import tkinter as tk

def build_ui(root, controller):
    """모든 위젯을 만들고 controller의 핸들러에 연결한다.
    반환값: 위젯 dict (controller가 나중에 접근/업데이트할 수 있게)
    """
    widgets = {}

    # 상단: URL 입력 + 버튼
    server_time_label = tk.Label(root, text="서버/로컬 시간: (미확인)")
    server_time_label.pack(pady=(30,5))
    
    url_des = tk.Label(root, text="🔽 url을 입력하세요")
    url_des.pack(pady=(5, 0))

    url_frame = tk.Frame(root)
    url_frame.pack(pady=5, anchor="center")  # 가로 중앙

    entry_url = tk.Entry(url_frame, width=20)
    entry_url.pack(side=tk.LEFT, pady=(5, 0))

    btn_fetch = tk.Button(url_frame, text="시간 불러오기",
                          command=controller.fetch_time_button)
    btn_fetch.pack(side=tk.LEFT)


    # 예약 시간 입력 (가로)
    tk.Label(root, text="예약 시간 입력 (년-월-일 시:분:초:밀리초)").pack(pady=(15,2))

    frame_date = tk.Frame(root)
    frame_date.pack(pady=(15,0), anchor="center")

    entry_year = tk.Entry(frame_date, width=5); entry_year.pack(side="left")
    tk.Label(frame_date, text="년").pack(side="left", padx=(0,2))
    entry_month = tk.Entry(frame_date, width=5); entry_month.pack(side="left")
    tk.Label(frame_date, text="월").pack(side="left", padx=(0,2))
    entry_day = tk.Entry(frame_date, width=5); entry_day.pack(side="left")
    tk.Label(frame_date, text="일").pack(side="left", padx=(0,2))

    frame_time = tk.Frame(root)
    frame_time.pack(pady=(0,10), anchor="center")

    entry_hour = tk.Entry(frame_time, width=3); entry_hour.pack(side="left")
    tk.Label(frame_time, text="시").pack(side="left", padx=(0,2))
    entry_minute = tk.Entry(frame_time, width=3); entry_minute.pack(side="left")
    tk.Label(frame_time, text="분").pack(side="left", padx=(0,2))
    entry_second = tk.Entry(frame_time, width=3); entry_second.pack(side="left")
    tk.Label(frame_time, text="초").pack(side="left", padx=(0,2))
    entry_millisecond = tk.Entry(frame_time, width=3); entry_millisecond.pack(side="left")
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
              command=controller.start_clicking).pack(pady=10)

    status_label = tk.Label(root, text="")
    status_label.pack(pady=14)

    footer_label = tk.Label(root, text="© lulu",
                            font=("Helvetica", 10), fg="#A4A4A4")
    footer_label.pack(pady=6)

    # 가이드 버튼(선택): 최초 100ms 후 비모달 팝업
    def show_guide():
        g = tk.Toplevel(root)
        g.title("사용 가이드")
        g.geometry("450x270")
        g.resizable(False, False)

        # tk.Label(root, text="🎯 AutoClicker 사용 가이드", font=("Helvetica", 15, "bold")).pack(pady=(10,5))

        msg = (
        "🎯 AutoClicker 사용 가이드\n\n"
        "1) URL을 입력한 후 '시간 불러오기'를 눌러 서버 시간을 확인하세요.\n"
        "   - URL이 비어있으면 사용 중인 기기의 시간을 기준으로 작동합니다.\n"
        "2) 예약할 시간을 입력하세요 (년-월-일 시:분:초:밀리초).\n"
        "   - ex. 2002년 9월 12일 9시 12분 12초 912ms.\n"
        "3) 우클릭으로 클릭할 좌표를 등록하세요.\n"
        "4) 클릭할 횟수를 입력하고 '클릭 예약 시작'을 누르세요.\n\n"
        "⚠️ 클릭이 안 될 경우\n"
        "설정 -> 개인정보 보호 및 보안 -> 손쉬운 사용 -> AutoClicker 활성화"
        )
        tk.Label(g, text=msg, justify="left", wraplength=480).pack(padx=10, pady=12)
        tk.Button(g, text="닫기", command=g.destroy).pack(pady=10)

    root.after(100, show_guide)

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