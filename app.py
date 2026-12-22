
import tkinter as tk
from tkinter import messagebox
from datetime import datetime

# 建立程式視窗
root = tk.Tk()
root.title("智慧停車場系統")
root.geometry("500x600")

# 儲存停車中的車輛資料
# 車牌號碼是 key，進場時間是 value
parking_records = {}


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


# 更新目前場內車輛資訊
def update_records():
    # 更新目前車輛數量
    count_label.config(
        text=f"目前場內車輛：{len(parking_records)} 台"
    )

    # 開放文字區域，準備更新內容
    records_text.config(state="normal")
    records_text.delete("1.0", tk.END)

    # 如果場內沒有車輛
    if len(parking_records) == 0:
        records_text.insert(tk.END, "目前沒有車輛停放。")

    else:
        # 顯示每台車的車牌與進場時間
        for plate, entry_time in parking_records.items():
            records_text.insert(
                tk.END,
                f"車牌號碼：{plate}\n"
                f"進場時間：{entry_time.strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"{'-' * 35}\n"
            )

    # 設定為唯讀，避免使用者修改車輛資訊
    records_text.config(state="disabled")


# 模擬車輛進場
def on_click():
    # 取得輸入的車牌號碼
    plate = entry.get().strip()

    # 檢查是否輸入車牌
    if plate == "":
        messagebox.showwarning("提醒", "請先輸入車牌號碼！")

    # 檢查車輛是否已經進場
    elif plate in parking_records:
        messagebox.showwarning("提醒", "這台車已經進場了！")

    else:
        # 記錄車牌與進場時間
        parking_records[plate] = datetime.now()

        # 更新場內車輛資訊
        update_records()

        # 模擬柵門開啟
        gate_label.config(
            text="柵門狀態：開啟",
            fg="green"
        )

        # 顯示進場成功訊息
        messagebox.showinfo(
            "進場成功",
            f"車牌辨識成功！\n"
            f"車牌號碼：{plate}\n"
            f"柵門已開啟，請車輛通過。"
        )

        # 模擬車輛通過後，柵門關閉
        gate_label.config(
            text="柵門狀態：關閉",
            fg="red"
        )

        # 清空輸入框
        entry.delete(0, tk.END)


# 模擬車輛出場
def on_exit():
    # 取得輸入的車牌號碼
    plate = entry.get().strip()

    # 檢查是否輸入車牌
    if plate == "":
        messagebox.showwarning("提醒", "請先輸入車牌號碼！")

    # 檢查車輛是否有進場紀錄
    elif plate not in parking_records:
        messagebox.showwarning(
            "提醒",
            "查無此車輛的進場紀錄！"
        )

    else:
        # 取得進場時間
        entry_time = parking_records[plate]

        # 取得目前出場時間
        exit_time = datetime.now()

        # 計算停車總秒數
        total_seconds = int(
            (exit_time - entry_time).total_seconds()
        )

        # 換算成小時、分鐘與秒數
        hours, remainder = divmod(total_seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        # 不滿一小時，以一小時計費
        charge_hours = max(
            1,
            (total_seconds + 3599) // 3600
        )

        # 每小時停車費 30 元
        parking_fee = charge_hours * 30

        # 模擬柵門開啟
        gate_label.config(
            text="柵門狀態：開啟",
            fg="green"
        )

        # 顯示出場結算資訊
        messagebox.showinfo(
            "車輛出場結算",
            f"車牌號碼：{plate}\n"
            f"進場時間：{entry_time.strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"出場時間：{exit_time.strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"停車時間：{hours} 小時 {minutes} 分鐘 {seconds} 秒\n"
            f"計費時數：{charge_hours} 小時\n"
            f"停車費用：{parking_fee} 元"
        )

        # 移除已出場的車輛紀錄
        del parking_records[plate]

        # 更新目前場內車輛資訊
        update_records()

        # 模擬車輛出場後，柵門關閉
        gate_label.config(
            text="柵門狀態：關閉",
            fg="red"
        )

        # 清空輸入框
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


# 啟動程式視窗
root.mainloop()
