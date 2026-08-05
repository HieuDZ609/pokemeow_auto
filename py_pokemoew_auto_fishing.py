import pyautogui
import time
import random
import re
import winsound
import pytesseract

# 1. Cấu hình Tesseract OCR
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# 2. Vùng tọa độ (Hãy đảm bảo bao trọn nút bấm cần câu ở phía dưới)
TEXT_REGION = (459, 642, 660, 246)  # Vùng chứa thông tin Rarity và Số lượng bóng
BALL_REGION = (450, 784, 651, 153)

def read_fishing_text():
    """Chụp ảnh vùng chat và lọc sạch chữ"""
    screenshot = pyautogui.screenshot(region=TEXT_REGION)
    text_lower = pytesseract.image_to_string(screenshot, config='--psm 6').lower()
    clean_text = re.sub(r'[•\*:\-\|]', ' ', text_lower)
    return clean_text

def check_for_captcha(text):
    """Bộ kiểm tra Captcha bảo vệ tài khoản"""
    if "captcha" in text or "wild captcha" in text:
        print("\n🚨🚨🚨 [CẢNH BÁO KHẨN CẤP] PHÁT HIỆN CAPTCHA! 🚨🚨🚨")
        for _ in range(10):
            winsound.Beep(2500, 500)
            time.sleep(0.1)
        return True
    return False

def fishing_loop():
    print("Script CÂU CÁ nâng cao sẽ chạy sau 5 giây. Hãy mở sẵn Discord!")
    time.sleep(5)
    
    while True:
        try:
            print("\n=========================================")
            print("🎣 [Giai đoạn 1] Thả cần câu (;f)...")
            pyautogui.typewrite(';f')
            pyautogui.press('enter')
            
            # Đợi 0.5 giây để bot xử lý lệnh thả cần ban đầu
            time.sleep(1.0)
            
            # Vòng lặp chờ phản hồi từ cá (Tối đa 12 giây)
            fish_status = "unknown"
            start_wait_time = time.time()
            
            while True:
                if time.time() - start_wait_time > 12:
                    print("⏱️ Quá thời gian chờ phản hồi. Qua lượt mới...")
                    break
                    
                current_text = read_fishing_text()
                
                # Check Captcha khẩn cấp
                if check_for_captcha(current_text):
                    return
                
                # TH1: Cá không cắn câu
                if "not even a nibble" in current_text or "nibble" in current_text:
                    print("💨 Cá không cắn câu (Not even a nibble). Hụt rồi!")
                    fish_status = "missed"
                    time.sleep(3) # Đợi 4 giây trước khi qua lượt mới
                    break
                
                # TH2: Cá cắn câu
                if "a bite" in current_text or "spawn the pokemon" in current_text:
                    print("🐟 [TÍN HIỆU] Oh! A bite! Cá đã cắn câu!")
                    fish_status = "hooked"
                    break
                    
                time.sleep(0.05) # Quét lại sau mỗi 0.2s để bắt kịp khoảnh khắc
            
            # Nếu cá cắn câu -> Chuyển sang Giai đoạn 2
        # Nếu cá cắn câu -> Chuyển sang Giai đoạn 2
            if fish_status == "hooked":
                print("🎯 [Giai đoạn 2] Đang quét tìm nút kéo cần câu...")
                
                rod_clicked = False
                start_search_time = time.time()
                
                # 1. Vòng lặp quét tìm nút cần câu (thử liên tục trong tối đa 3 giây)
                while time.time() - start_search_time < 3.0:
                    rod_btn_location = pyautogui.locateOnScreen(
                        'fish_rod_btn.png', 
                        region=TEXT_REGION, 
                        confidence=0.92  # Giảm nhẹ confidence xuống 0.92 để bắt hình dễ hơn
                    )
                    
                    if rod_btn_location is not None:
                        btn_center = pyautogui.center(rod_btn_location)
                        pyautogui.moveTo(btn_center.x, btn_center.y, duration=random.uniform(0.05, 0.15))
                        pyautogui.click()
                        print("🎣 Đã bấm nút kéo cần! Đợi Pokémon xuất hiện...")
                        rod_clicked = True
                        break # Tìm thấy và click thành công -> Bứt khỏi vòng lặp quét nút
                    
                    time.sleep(0.05) # Quét lại mỗi 0.05s
                
                # 2. Sau khi đã bấm nút kéo cần (hoặc quá giờ)
                if rod_clicked:
                    # Đợi 2.5 giây để Pokémon spawn ra
                    time.sleep(2.7)
                    
                    # Vòng lặp quét tìm nút Pokeball (thử liên tục trong 2 giây)
                    print("🔴 Tiến hành tìm nút ném Pokeball...")
                    ball_clicked = False
                    start_ball_time = time.time()
                    
                    while time.time() - start_ball_time < 4.0:
                        ball_location = pyautogui.locateOnScreen(
                            'pokeball.png', 
                            region=BALL_REGION, 
                            confidence=0.95
                        )
                        
                        if ball_location is not None:
                            ball_center = pyautogui.center(ball_location)
                            pyautogui.moveTo(ball_center.x, ball_center.y, duration=random.uniform(0.1, 0.25))
                            pyautogui.click()
                            print("🎯 Đã ném Pokeball thành công!")
                            ball_clicked = True
                            break
                        
                        time.sleep(0.05)
                        
                    if not ball_clicked:
                        print("❌ Không tìm thấy nút pokeball.png trên màn hình để click.")
                else:
                    print("❌ Quá thời gian tìm kiếm, không thấy nút cần câu (fish_rod_btn.png).")

            # Cooldown sau mỗi lượt câu (Old rod thường có cooldown tầm 15s)
            cooldown = random.uniform(21, 22)
            print(f"⏱️ Nghỉ ngơi. Chờ {cooldown:.2f} giây cho lượt câu tiếp theo...")
            time.sleep(cooldown)
            
        except KeyboardInterrupt:
            print("\nĐã dừng script câu cá.")
            break
        except Exception as e:
            print(f"Lỗi hệ thống: {e}")
            time.sleep(5)

if __name__ == "__main__":

    fishing_loop()