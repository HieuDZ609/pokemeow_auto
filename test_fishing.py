import pyautogui
import time
import random

# Vùng quét chữ và nút câu (Khớp với tọa độ bạn cài)
TEXT_REGION = (437, 646, 632, 230)

def test_find_rod_button():
    print("🔍 Bắt đầu test tìm nút cần câu sau 3 giây...")
    print("👉 Hãy mở sẵn cửa sổ Discord có nút chiếc cần câu trên màn hình!")
    time.sleep(3)
    
    print("\n-----------------------------------------")
    print("🔄 Đang tiến hành quét vùng TEXT_REGION...")
    
    start_time = time.time()
    found = False
    
    # Quét liên tục trong 5 giây để test độ nhạy
    while time.time() - start_time < 5.0:
        # Thử tìm hình ảnh fish_rod_btn.png
        location = pyautogui.locateOnScreen(
            'fish_rod_btn.png',
            region=TEXT_REGION,
            confidence=0.92
        )
        
        if location is not None:
            found = True
            center = pyautogui.center(location)
            print(f"✅ TÌM THẤY NÚT CẦN CÂU!")
            print(f"   📍 Tọa độ vùng: {location}")
            print(f"   🎯 Tâm điểm Click: X={center.x}, Y={center.y}")
            
            # Di chuyển chuột đến vị trí nút để bạn kiểm tra mắt thường
            pyautogui.moveTo(center.x, center.y, duration=0.5)
            print("🖱️ Đã di chuyển chuột đến vị trí nút thành công.")
            break
            
        time.sleep(0.1)
        
    if not found:
        print("❌ KHÔNG TÌM THẤY NÚT CẦN CÂU!")
        print("💡 Nguyên nhân có thể do:")
        print("   1. Tọa độ TEXT_REGION chưa bao trọn nút bấm.")
        print("   2. File 'fish_rod_btn.png' bị cắt thừa/thiếu viền hoặc lệch độ phân giải.")
        print("   3. Hãy thử giảm confidence xuống 0.88 - 0.90 để test thử.")

if __name__ == "__main__":
    test_find_rod_button()