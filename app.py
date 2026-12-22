import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import database

# 建立程式視窗
root = tk.Tk()
root.title("智慧停車場系統")
root.geometry("500x600")

# 初始化本機 SQLite 資料庫（取代原本的 parking_records 字典）
database.init_db()

# 柵門自動關閉計時器代碼
gate_timer_id = None


def set_gate_open(duration_ms=3000):
    global gate_timer_id
    if gate_timer_id is not None:
        root.after_cancel(gate_timer_id)
    gate_label.config(text="柵門狀態：開啟", fg="green")
    gate_timer_id = root.after(duration_ms, close_gate)


def close_gate():
    global gate_timer_id
    gate_timer_id = None
    gate_label.config(text="柵門狀態：關閉", fg="red")


# 顯示系統標題
label = tk.Label(
    root,
    text="智慧停車場管理系統",
    font=("Arial", 16)
)
label.pack(pady=15)


# 顯示柵門狀態
gate_label = tk.Label(
    root,
    text="柵門狀態：關閉",
    font=("Arial", 12),
    fg="red"
)
gate_label.pack(pady=5)


# 建立車牌輸入框
entry = tk.Entry(root, font=("Arial", 12))
entry.pack(pady=10)


# 顯示目前場內車輛數量
count_label = tk.Label(
    root,
    text="目前場內車輛：0 台",
    font=("Arial", 12)
)
count_label.pack(pady=5)


# 建立車輛資訊顯示區域
records_frame = tk.Frame(root)
records_frame.pack(fill="both", expand=True, padx=20, pady=10)

# 建立捲動條
scrollbar = tk.Scrollbar(records_frame)
scrollbar.pack(side="right", fill="y")

# 建立文字顯示區域
records_text = tk.Text(
    records_frame,
    height=10,
    width=45,
    font=("Arial", 10),
    yscrollcommand=scrollbar.set,
    state="disabled"
)
records_text.pack(side="left", fill="both", expand=True)

# 設定捲動條控制文字區域
scrollbar.config(command=records_text.yview)


# 更新目前場內車輛資訊（從 SQLite 讀取）
def update_records():
    active_records = database.get_all_active()

    count_label.config(
        text=f"目前場內車輛：{len(active_records)} 台"
    )

    records_text.config(state="normal")
    records_text.delete("1.0", tk.END)

    if len(active_records) == 0:
        records_text.insert(tk.END, "目前沒有車輛停放。")
    else:
        for plate, entry_time in active_records:
            records_text.insert(
                tk.END,
                f"車牌號碼：{plate}\n"
                f"進場時間：{entry_time.strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"{'-' * 35}\n"
            )

    records_text.config(state="disabled")


# 模擬車輛進場
def on_click():
    plate = database.normalize_plate(entry.get())

    if plate == "":
        messagebox.showwarning("提醒", "請先輸入車牌號碼！")
    elif database.is_parked(plate):
        messagebox.showwarning("提醒", "這台車已經進場了！")
    else:
        entry_time = datetime.now()
        database.add_vehicle(plate, entry_time)

        update_records()
        set_gate_open(3000)

        messagebox.showinfo(
            "進場成功",
            f"車牌辨識成功！\n"
            f"車牌號碼：{plate}\n"
            f"進場時間：{entry_time.strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"柵門已開啟，請車輛通過。"
        )

        entry.delete(0, tk.END)


# 模擬車輛出場
def on_exit():
    plate = database.normalize_plate(entry.get())

    if plate == "":
        messagebox.showwarning("提醒", "請先輸入車牌號碼！")
    else:
        entry_time = database.get_entry_time(plate)

        if entry_time is None:
            messagebox.showwarning(
                "提醒",
                "查無此車輛的進場紀錄！"
            )
        else:
            exit_time = datetime.now()
            total_seconds = max(0, int((exit_time - entry_time).total_seconds()))

            hours, remainder = divmod(total_seconds, 3600)
            minutes, seconds = divmod(remainder, 60)

            charge_hours = max(1, (total_seconds + 3599) // 3600)
            parking_fee = charge_hours * 30

            set_gate_open(3000)

            messagebox.showinfo(
                "車輛出場結算",
                f"車牌號碼：{plate}\n"
                f"進場時間：{entry_time.strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"出場時間：{exit_time.strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"停車時間：{hours} 小時 {minutes} 分鐘 {seconds} 秒\n"
                f"計費時數：{charge_hours} 小時\n"
                f"停車費用：{parking_fee} 元"
            )

            database.remove_vehicle(plate)
            update_records()
            entry.delete(0, tk.END)


# 建立車輛進場按鈕
button = tk.Button(
    root,
    text="模擬車輛進場",
    command=on_click,
    font=("Arial", 12)
)
button.pack(pady=5)


# 建立車輛出場按鈕
exit_button = tk.Button(
    root,
    text="模擬車輛出場",
    command=on_exit,
    font=("Arial", 12)
)
exit_button.pack(pady=5)


# 啟動前先載入資料庫中的場內車輛
update_records()

# 啟動程式視窗
root.mainloop()