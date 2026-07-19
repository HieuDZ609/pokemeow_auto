import pyautogui
import time
import random
import re
import winsound
from PIL import Image
import pytesseract

# 1. Cấu hình đường dẫn Tesseract OCR (Thay đổi đường dẫn đúng với máy của bạn)
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# 2. Định nghĩa các vùng quét cố định trên Discord (Thay đổi con số cho khớp màn hình của bạn)
TEXT_REGION = (492, 375, 610, 574)  # Vùng chứa thông tin Rarity và Số lượng bóng
BALL_REGION = (485, 900, 396, 52)  # Vùng chứa các nút bấm để click

def read_discord_message():
    """Chụp ảnh vùng tin nhắn và chuyển thành văn bản chữ"""
    # Chụp riêng vùng text
    screenshot = pyautogui.screenshot(region=TEXT_REGION)
    # Chuyển ảnh thành chữ (Sử dụng cấu hình tăng độ chính xác cho văn bản tiếng Anh)
    text = pytesseract.image_to_string(screenshot, config='--psm 6')
    return text

def check_for_captcha(text):
    """Kiểm tra xem văn bản quét được có chứa từ khóa Captcha hay không"""
    text_lower = text.lower()
    if "captcha" in text_lower or "wild captcha" in text_lower or "answer to the captcha" in text_lower:
        print("\n🚨🚨🚨 [CẢNH BÁO KHẨN CẤP] PHÁT HIỆN CAPTCHA XUẤT HIỆN! 🚨🚨🚨")
        print("Dừng toàn bộ script ngay lập tức để bảo vệ tài khoản...")
        
        # Phát còi hú báo động liên tục 10 lần để gọi bạn lại máy tính
        for _ in range(5):
            winsound.Beep(2500, 500)  # Tần số 2500Hz, kêu trong 500ms
            time.sleep(0.1)
        return True
    return False

def analyze_battle_situation(text):
    """
    Phiên bản tối giản: Xóa bỏ hoàn toàn dấu chấm tròn và ký tự đặc biệt,
    chỉ giữ lại chữ và số để Regex quét chính xác.
    """
    balls_inventory = {"pokeball": 0, "greatball": 0, "ultraball": 0, "masterball": 0}
    rarity = "Unknown"
    
    # 1. Chuyển về chữ thường
    text_lower = text.lower()
    
    # 2. Xóa sạch dấu chấm tròn (•), dấu sao (*), dấu hai chấm (:) và ký tự lạ, thay bằng khoảng trắng
    clean_text = re.sub(r'[•\*:\-\|]', ' ', text_lower)
    
    # [DEBUG] In ra văn bản sau khi đã dọn dẹp sạch sẽ
    print("\n--- [DEBUG] VĂN BẢN ĐÃ LỌC SẠCH ---")
    print(clean_text)
    print("------------------------------------\n")
    
    # 3. Xác định Rarity nhanh
    if "common" in clean_text: rarity = "Common"
    elif "uncommon" in clean_text: rarity = "Uncommon"
    elif "super rare" in clean_text: rarity = "Super Rare"
    elif "rare" in clean_text: rarity = "Rare"
    elif "legendary" in clean_text: rarity = "Legendary"
    elif "shiny" in clean_text: rarity = "Shiny"

    # 4. Regex quét số lượng bóng trực tiếp từ chuỗi đã sạch
    # Tìm chữ tên bóng (chấp nhận sai chính tả đuôi như ultrabal), đi qua khoảng trắng và lấy số
    poke_match = re.search(r'p[o|0]k\w*\s+(\d+)', clean_text)
    great_match = re.search(r'gre\w*\s+(\d+)', clean_text)
    
    # SỬA Ở ĐÂY: Chấp nhận từ bắt đầu bằng 'u' và có chứa 't', 's', hoặc 'l' để bắt được cả 'ustraballs'
    ultra_match = re.search(r'u[l|s|t|i]\w*\s+(\d+)', clean_text)
    
    master_match = re.search(r'ma[s|t]\w*\s+(\d+)', clean_text)
    # Gán giá trị vào kho
    if poke_match: balls_inventory["pokeball"] = int(poke_match.group(1))
    if great_match: balls_inventory["greatball"] = int(great_match.group(1))
    if ultra_match: balls_inventory["ultraball"] = int(ultra_match.group(1))
    if master_match: balls_inventory["masterball"] = int(master_match.group(1))

    return rarity, balls_inventory

def choose_ball_to_click(rarity, inventory):
    """Quyết định ném bóng nào dựa trên Rarity và số lượng bóng còn lại"""
    print(f"[LOG] Phát hiện Pokémon hệ: {rarity}")
    print(f"[LOG] Túi bóng hiện tại: {inventory}")
    
    # Logic chọn bóng (Có thể tùy chỉnh theo ý bạn)
    if rarity in ["Legendary", "Shiny"]:
        if inventory["masterball"] > 0:
            return "masterball.png"
        elif inventory["premierball"] > 0:
            return "premierball.png"
        else:
            print("⚠️ CẢNH BÁO: Gặp hàng hiếm nhưng HẾT Masterball! Thử dùng Ultraball...")
            return "ultraball.png"
            
    elif rarity == "Super Rare":
        return "ultraball.png" if inventory["ultraball"] > 0 else "greatball.png"
        
    elif rarity == "Rare":
        return "greatball.png" if inventory["greatball"] > 0 else "pokeball.png"
        
    else: # Mặc định cho Common / Uncommon / Unknown
        return "pokeball.png" if inventory["pokeball"] > 0 else "pokeball.png"

def auto_catch_loop():
    print("Script sẽ chạy sau 5 giây. Hãy mở cửa sổ Discord!")
    time.sleep(5)
    
    while True:
        try:
            print("\n==============================")
            # 1. Gõ lệnh ;p
            pyautogui.typewrite(';p')
            pyautogui.press('enter')
            
            # Đợi bot hiển thị tin nhắn đầy đủ
            time.sleep(2.5)
            
            # 2. Đọc và phân tích thông tin
            message_text = read_discord_message()

            if check_for_captcha(message_text):
                print("Script đã ngắt kết nối an toàn. Hãy tự nhập tay giải Captcha trên Discord ngay!")
                break  # Thoát khỏi vòng lặp, dừng chương trình hoàn toàn

            rarity, inventory = analyze_battle_situation(message_text)
            
            # 3. Chọn loại bóng cần tìm hình ảnh để click
            target_ball_img = choose_ball_to_click(rarity, inventory)
            
            # 4. Quét hình ảnh quả bóng mục tiêu trong vùng BALL_REGION
            print(f"Đang tìm nút bấm cho: {target_ball_img}...")
            ball_location = pyautogui.locateOnScreen(
                target_ball_img, 
                region=BALL_REGION, 
                confidence=0.95
            )
            
            if ball_location is not None:
                ball_center = pyautogui.center(ball_location)
                pyautogui.moveTo(ball_center.x, ball_center.y, duration=random.uniform(0.2, 0.5))
                pyautogui.click()
                print("🎯 Đã click ném bóng!")
            else:
                print("❌ Không tìm thấy nút bóng trên màn hình. Có thể chữ quét bị sai hoặc bot lag.")
            
            # Cooldown ngẫu nhiên
            cooldown = random.uniform(9.0, 14.0)
            print(f"Chờ {cooldown:.2f} giây cho lượt kế tiếp...")
            time.sleep(cooldown)
            
        except KeyboardInterrupt:
            print("\nĐã dừng script.")
            break
        except Exception as e:
            print(f"Lỗi hệ thống: {e}")
            time.sleep(5)

if __name__ == "__main__":
    auto_catch_loop()