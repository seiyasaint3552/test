import customtkinter as ctk
import socket
import requests
import threading
import time
import sys
from PIL import Image, ImageDraw
from pystray import Icon, Menu, MenuItem


class GreenLightIPApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- 視窗基礎設定 ---
        self.title("IP 監控")
        self.geometry("300x340")
        self.resizable(False, False)
        self.attributes("-alpha", 0.92)
        self.protocol('WM_DELETE_WINDOW', self.hide_window)

        # --- 配色 ---
        self.bg_color = "#0B0E14"
        self.card_color = "#1A1B26"
        self.accent_color = "#7AA2F7"
        self.ok_color = "#9ECE6A"  # 正常的綠色
        self.fail_color = "#F7768E"  # 斷線的紅色

        self.configure(fg_color=self.bg_color)

        # --- UI 佈局 ---
        # 頂部框架
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.pack(pady=(15, 0), padx=15, fill="x")

        self.label_title = ctk.CTkLabel(self.header_frame, text="網路監控",
                                        font=("Microsoft JhengHei", 18, "bold"),
                                        text_color="#FFFFFF")
        self.label_title.pack(side="left")

        self.topmost_switch = ctk.CTkSwitch(self.header_frame, text="置頂",
                                            font=("Microsoft JhengHei", 12, "bold"),
                                            text_color="#FFFFFF",
                                            width=40,
                                            command=self.toggle_topmost,
                                            progress_color=self.accent_color)
        self.topmost_switch.pack(side="right")

        # 狀態燈號 (初始為偵測中)
        self.status_text = ctk.CTkLabel(self, text="● 偵測中...",
                                        font=("Microsoft JhengHei", 12, "bold"),
                                        text_color="#FFFFFF")
        self.status_text.pack(pady=(5, 5))

        # 資訊列
        self.local_val = self.create_info_block("區域網路 IP")
        self.public_val = self.create_info_block("網際網路 IP")

        # 底部最後更新時間
        self.last_update_label = ctk.CTkLabel(self, text="更新中...",
                                              font=("Consolas", 11),
                                              text_color="#FFFFFF")
        self.last_update_label.pack(side="bottom", pady=10)

        # 功能啟動
        self.create_tray_icon()
        threading.Thread(target=self.auto_refresh, daemon=True).start()

    def create_info_block(self, title):
        frame = ctk.CTkFrame(self, fg_color=self.card_color, corner_radius=12, border_width=1, border_color="#24283B")
        frame.pack(pady=8, padx=15, fill="x")

        # 標籤文字 (大白字)
        title_lbl = ctk.CTkLabel(frame, text=title, font=("Microsoft JhengHei", 14, "bold"), text_color="#FFFFFF")
        title_lbl.pack(pady=(8, 0))

        content_frame = ctk.CTkFrame(frame, fg_color="transparent")
        content_frame.pack(pady=(0, 8), padx=10, fill="x")

        # IP 數值 (超大字)
        val_lbl = ctk.CTkLabel(content_frame, text="...", font=("Consolas", 24, "bold"), text_color="#FFFFFF")
        val_lbl.pack(side="left", expand=True, padx=(20, 0))

        # 複製按鈕
        btn = ctk.CTkButton(content_frame, text="複製", width=45, height=28,
                            fg_color="#364A82", hover_color=self.accent_color,
                            text_color="#FFFFFF",
                            font=("Microsoft JhengHei", 11, "bold"),
                            command=lambda: self.copy_ip(val_lbl.cget("text")))
        btn.pack(side="right", padx=5)

        return val_lbl

    def toggle_topmost(self):
        self.attributes("-topmost", True if self.topmost_switch.get() else False)

    def create_tray_icon(self):
        img = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.ellipse((8, 8, 56, 56), fill=(122, 162, 247, 255))
        menu = Menu(MenuItem('開啟', self.show_window, default=True), MenuItem('退出', self.exit_app))
        self.icon = Icon("IPMonitor", img, "IP 監控", menu)
        threading.Thread(target=self.icon.run, daemon=True).start()

    def hide_window(self):
        self.withdraw()

    def show_window(self):
        self.deiconify()
        if self.topmost_switch.get(): self.attributes("-topmost", True)

    def exit_app(self):
        self.icon.stop()
        self.destroy()
        sys.exit()

    def auto_refresh(self):
        while True:
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(("8.8.8.8", 80))
                local = s.getsockname()[0]
                s.close()
                public = requests.get('https://api.ipify.org', timeout=3).text
                self.after(0, lambda l=local, p=public: self.update_ui(l, p, True))
            except:
                self.after(0, lambda: self.update_ui("0.0.0.0", "離線", False))
            time.sleep(5)

    def update_ui(self, l, p, online):
        self.local_val.configure(text=l)
        self.public_val.configure(text=p)

        # 關鍵修改：網路正常時，文字與圓點變綠色
        if online:
            self.status_text.configure(text="● 網路正常", text_color=self.ok_color)
        else:
            self.status_text.configure(text="● 網路斷線", text_color=self.fail_color)

        self.last_update_label.configure(text=f"最後更新: {time.strftime('%H:%M:%S')}")

    def copy_ip(self, content):
        if "." not in content or content == "0.0.0.0": return
        self.clipboard_clear()
        self.clipboard_append(content)


if __name__ == "__main__":
    app = GreenLightIPApp()
    app.mainloop()