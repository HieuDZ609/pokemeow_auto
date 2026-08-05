import pyautogui
import time
import random
import re
import winsound
import threading
import queue
import os
import pygetwindow as gw
import tkinter as tk
from pathlib import Path
from tkinter import ttk, scrolledtext
from PIL import Image, ImageTk
import pytesseract

# Lấy đường dẫn tuyệt đối tới thư mục assets
BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"

# 1. Cấu hình đường dẫn Tesseract OCR
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# 2. Định nghĩa các vùng quét cố định trên Discord (Thay đổi con số cho khớp màn hình của bạn)
TEXT_REGION = (434, 277, 661, 657)    # Vùng chứa thông tin Rarity và Số lượng bóng
BALL_REGION = (450, 784, 651, 153)    # Vùng chứa các nút bấm bóng
RESULT_REGION = (483, 675, 366, 250)  # VÙNG QUÉT MỚI: Vùng chứa dấu tick / cross kết quả

class AutoBotApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("PokeBot Auto")

        width = 360
        height = 640
        
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
        x_position = screen_width - width - 20
        y_position = 50
        
        #Thiết lập vị trí hiển thị
        self.geometry(f"{width}x{height}+{x_position}+{y_position}")
        self.resizable(False, True)
        self.attributes("-topmost", True) # Luôn nằm trên cùng màn hình

        self.img_refs = []
        # Biến trạng thái
        self.is_running = False
        self.is_paused = False
        self.log_queue = queue.Queue()

        # Thống kê: [Số bóng đã xài, Số bóng bắt thành công]
        self.stats = {
            "pokeball": {"used": 0, "caught": 0},
            "greatball": {"used": 0, "caught": 0},
            "ultraball": {"used": 0, "caught": 0},
            "premierball": {"used": 0, "caught": 0},
            "masterball": {"used": 0, "caught": 0}
        }

        self.create_widgets()
        self.check_log_queue()

    def focus_discord(self):
        """Tìm cửa sổ Discord và đưa nó lên phía trước"""
        try:
            # Tìm tất cả cửa sổ có chứa chữ "Discord" trong tiêu đề
            discord_windows = [w for w in gw.getWindowsWithTitle('Discord') if w.title]
            
            if discord_windows:
                win = discord_windows[0]
                
                # Nếu Discord đang bị thu nhỏ (minimize), khôi phục lại
                if win.isMinimized:
                    win.restore()
                
                # Đưa cửa sổ lên trên cùng và kích hoạt
                win.activate()
                self.log("🪟 Đã kích hoạt cửa sổ Discord!")
                return True
            else:
                self.log("⚠️ Không tìm thấy cửa sổ Discord đang mở!")
                return False
        except Exception as e:
            self.log(f"⚠️ Lỗi khi đưa Discord lên đầu: {e}")
            return False

    def create_widgets(self):
        # --- KHUNG 1: THỐNG KÊ SỐ BÓNG ĐÃ DÙNG & BẮT ĐƯỢC ---
        stats_frame = ttk.LabelFrame(self, text=" Thống kê bóng ( Dùng | Bắt thành công ) ", padding=(10, 5))
        stats_frame.pack(fill="x", padx=10, pady=5)

        self.ball_used_labels = {}
        self.ball_caught_labels = {}

        balls_info = [
            ("Pokeball", os.path.join(ASSETS_DIR, "poke-ball.png"), "pokeball"),
            ("Greatball", os.path.join(ASSETS_DIR, "great-ball.png"), "greatball"),
            ("Ultraball", os.path.join(ASSETS_DIR, "ultra-ball.png"), "ultraball"),
            ("Premierball", os.path.join(ASSETS_DIR, "premier-ball.png"), "premierball"),
            ("Masterball", os.path.join(ASSETS_DIR, "master-ball.png"), "masterball")
        ]

        for name, img_path, key in balls_info:
            row_frame = ttk.Frame(stats_frame)
            row_frame.pack(fill="x", pady=2)

            # Khởi tạo Icon
            if os.path.exists(img_path):
                pil_img = Image.open(img_path).resize((18, 18), Image.Resampling.LANCZOS)
                photo_img = ImageTk.PhotoImage(pil_img)
                self.img_refs.append(photo_img)
                
                lbl_icon = tk.Label(row_frame, image=photo_img, bg=self.cget("bg"))
                lbl_icon.pack(side="left", padx=(0, 4))

            # Tên bóng 
            lbl_title = ttk.Label(row_frame, text=f"{name}:", font=("Segoe UI", 9, "bold"))
            lbl_title.pack(side="left")
            
            # Khung chứa số liệu bên phải
            val_frame = ttk.Frame(row_frame)
            val_frame.pack(side="right")

            # Số bóng đã dùng
            lbl_used = ttk.Label(val_frame, text="0", font=("Segoe UI", 9, "bold"), foreground="#0078D4")
            lbl_used.pack(side="left")

            # Dấu gạch phân cách màu xanh lá
            lbl_sep = tk.Label(val_frame, text=" | ", font=("Segoe UI", 9, "bold"), fg="#107C41")
            lbl_sep.pack(side="left")

            # Số bóng bắt thành công (chữ màu xanh lá)
            lbl_caught = tk.Label(val_frame, text="0", font=("Segoe UI", 9, "bold"), fg="#107C41")
            lbl_caught.pack(side="left")

            self.ball_used_labels[key] = lbl_used
            self.ball_caught_labels[key] = lbl_caught

        # --- KHUNG 2: NÚT ĐIỀU KHIỂN ---
        ctrl_frame = ttk.Frame(self, padding=(10, 5))
        ctrl_frame.pack(fill="x", padx=10)

        self.btn_start = ttk.Button(ctrl_frame, text="▶ Start Bot", command=self.start_bot)
        self.btn_start.pack(side="left", expand=True, fill="x", padx=2)

        self.btn_pause = ttk.Button(ctrl_frame, text="⏸ Pause", command=self.toggle_pause, state="disabled")
        self.btn_pause.pack(side="left", expand=True, fill="x", padx=2)

        # --- KHUNG 3: NHẬT KÝ HOẠT ĐỘNG (LOG) ---
        log_frame = ttk.LabelFrame(self, text=" Nhật ký hoạt động ", padding=(5, 5))
        log_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.log_area = scrolledtext.ScrolledText(
            log_frame, 
            wrap=tk.WORD, 
            font=("Consolas", 8),
            bg="#1E1E1E", 
            fg="#D4D4D4"
        )
        self.log_area.pack(fill="both", expand=True)

    def log(self, message):
        """Đưa tin nhắn vào hàng đợi để thread giao diện cập nhật"""
        self.log_queue.put(message)

    def check_log_queue(self):
        """Quét hàng đợi và in log ra GUI"""
        while not self.log_queue.empty():
            msg = self.log_queue.get()
            self.log_area.insert(tk.END, msg + "\n")
            self.log_area.see(tk.END)
        self.after(100, self.check_log_queue)

    def update_ball_used(self, ball_type):
        """Tăng số lượng bóng ĐÃ DÙNG"""
        if ball_type in self.stats:
            self.stats[ball_type]["used"] += 1
            self.ball_used_labels[ball_type].config(text=str(self.stats[ball_type]["used"]))

    def update_ball_caught(self, ball_type):
        """Tăng số lượng bóng BẮT THÀNH CÔNG"""
        if ball_type in self.stats:
            self.stats[ball_type]["caught"] += 1
            self.ball_caught_labels[ball_type].config(text=str(self.stats[ball_type]["caught"]))

    def start_bot(self):
        if not self.is_running:
            self.is_running = True
            self.btn_start.config(state="disabled")
            self.btn_pause.config(state="normal", text="⏸ Pause")
            self.focus_discord()
            # Chạy logic bot ở thread riêng
            threading.Thread(target=self.auto_catch_loop, daemon=True).start()

    def toggle_pause(self):
        if self.is_paused:
            self.is_paused = False
            self.btn_pause.config(text="⏸ Pause")
            self.log("▶️ Đã tiếp tục chạy!")
        else:
            self.is_paused = True
            self.btn_pause.config(text="▶ Resume")
            self.log("⏸️ Đã tạm dừng!")

    # --- LOGIC TỰ ĐỘNG CỦA BOT ---
    def read_discord_message(self):
        screenshot = pyautogui.screenshot(region=TEXT_REGION)
        return pytesseract.image_to_string(screenshot, config='--psm 6')

    def check_for_captcha(self, text):
        text_lower = text.lower()
        if "captcha" in text_lower or "wild captcha" in text_lower or "answer to the captcha" in text_lower:
            self.log("\n🚨🚨🚨 [CẢNH BÁO] PHÁT HIỆN CAPTCHA! 🚨🚨🚨")
            self.log("Dừng toàn bộ script ngay lập tức...")
            for _ in range(10):
                winsound.Beep(2500, 1000)
                time.sleep(0.1)
            return True
        return False

    def analyze_battle_situation(self, text):
        inventory = {"pokeball": 0, "greatball": 0, "ultraball": 0, "premierball": 0, "masterball": 0}
        rarity = "Unknown"
        
        text_lower = text.lower()
        clean_text = re.sub(r'[•\*:\-\|]', ' ', text_lower)
        
        if "common" in clean_text: rarity = "Common"
        elif "uncommon" in clean_text: rarity = "Uncommon"
        elif "super rare" in clean_text: rarity = "Super Rare"
        elif "rare" in clean_text: rarity = "Rare"
        elif "legendary" in clean_text: rarity = "Legendary"
        elif "shiny" in clean_text: rarity = "Shiny"

        poke_match = re.search(r'p[o|0]k\w*\s+(\d+)', clean_text)
        great_match = re.search(r'gre\w*\s+(\d+)', clean_text)
        ultra_match = re.search(r'u[l|s|t|i]\w*\s+(\d+)', clean_text)
        premier_match = re.search(r'premier\w*\s+(\d+)', clean_text)
        master_match = re.search(r'ma[s|t]\w*\s+(\d+)', clean_text)

        if poke_match: inventory["pokeball"] = int(poke_match.group(1))
        if great_match: inventory["greatball"] = int(great_match.group(1))
        if ultra_match: inventory["ultraball"] = int(ultra_match.group(1))
        if premier_match: inventory["premierball"] = int(premier_match.group(1))
        if master_match: inventory["masterball"] = int(master_match.group(1))

        return rarity, inventory

    def choose_ball_to_click(self, rarity, inventory):
        self.log(f"[LOG] Pokémon: {rarity}")
        
        if rarity in ["Legendary", "Shiny"]:
            if inventory["masterball"] > 0: return "masterball.png", "masterball"
            elif inventory["premierball"] > 0: return "premierball.png", "premierball"
            else: return "ultraball.png", "ultraball"
                
        elif rarity == "Super Rare":
            return ("ultraball.png", "ultraball") if inventory["ultraball"] > 0 else ("greatball.png", "greatball")
            
        elif rarity == "Rare":
            return ("greatball.png", "greatball") if inventory["greatball"] > 0 else ("pokeball.png", "pokeball")
            
        else:
            return ("pokeball.png", "pokeball") if inventory["pokeball"] > 0 else ("pokeball.png", "pokeball")

    def check_catch_result(self, used_ball_key):
        """Quét chữ kết quả trong RESULT_REGION dùng Tesseract OCR"""
        self.log("Đang chờ phản hồi kết quả từ bot...")
        time.sleep(2.5)  # Đợi Discord cập nhật tin nhắn kết quả

        try:
            screenshot = pyautogui.screenshot(region=RESULT_REGION)
            result_text = pytesseract.image_to_string(screenshot, config='--psm 6').lower()
            clean_text = re.sub(r'[^a-z0-9\s]', '', result_text)
            #Kiểm tra các từ khóa chiến thắng ("you earned", "pokecoins", "ac")
            if "you earned" in clean_text or "pokecoins" in clean_text or "ac" in clean_text:
                self.log("🎉 BẮT THÀNH CÔNG!")
                self.update_ball_caught(used_ball_key)  # Cập nhật GUI an toàn
            else:
                self.log("💥 BẮT THẤT BẠI!")

        except Exception as e:
            self.log(f"⚠️ Lỗi khi quét OCR kết quả: {e}")

    def auto_catch_loop(self):
        self.log("Script sẽ chạy sau 5 giây. Hãy mở Discord!")
        time.sleep(5)
        
        loop_count = 0
        next_long_break = random.randint(7, 10)

        while self.is_running:
            try:
                while self.is_paused:
                    time.sleep(0.5)

                self.log("\n==============================")
                pyautogui.typewrite(';p')
                pyautogui.press('enter')
                
                time.sleep(2.5)
                
                message_text = self.read_discord_message()

                if self.check_for_captcha(message_text):
                    self.is_running = False
                    self.btn_start.config(state="normal")
                    self.btn_pause.config(state="disabled")
                    break

                rarity, inventory = self.analyze_battle_situation(message_text)
                target_ball_img, ball_key = self.choose_ball_to_click(rarity, inventory)
                
                self.log(f"Đang tìm nút bóng: {target_ball_img}...")
                
                ball_location = pyautogui.locateOnScreen(
                    target_ball_img, 
                    region=BALL_REGION, 
                    confidence=0.95
                )
                
                if ball_location is not None:
                    ball_center = pyautogui.center(ball_location)
                    pyautogui.moveTo(ball_center.x, ball_center.y, duration=random.uniform(0.2, 0.5))
                    pyautogui.click()
                    self.log("🎯 Đã click ném bóng!")
                    
                    # Cập nhật số bóng đã xài
                    self.update_ball_used(ball_key)

                    # Quét xem có xuất hiện ảnh Tick/Cross không
                    self.check_catch_result(ball_key)
                else:
                    self.log("❌ Không tìm thấy nút bóng.")

                # Cooldown ngắn
                cooldown = random.uniform(9.0, 13.0)
                self.log(f"Chờ {cooldown:.1f}s...")
                
                start_time = time.time()
                while time.time() - start_time < cooldown:
                    if self.is_paused:
                        while self.is_paused: time.sleep(0.5)
                        break
                    time.sleep(0.2)

                loop_count += 1

                # Lượt nghỉ dài
                if loop_count >= next_long_break:
                    rest_time = random.uniform(60, 70)
                    self.log(f"\n😴 Nghỉ dài {rest_time:.1f}s...")
                    
                    start_rest = time.time()
                    while time.time() - start_rest < rest_time:
                        if self.is_paused:
                            while self.is_paused: time.sleep(0.5)
                            break
                        time.sleep(0.5)

                    self.log("✅ Kết thúc nghỉ dài.\n")
                    loop_count = 0
                    next_long_break = random.randint(7, 15)

            except Exception as e:
                self.log(f"Lỗi: {e}")
                time.sleep(5)

if __name__ == "__main__":
    app = AutoBotApp()
    app.mainloop()