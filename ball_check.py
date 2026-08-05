import pyautogui
import time
import random

# Tắt tính năng tự động click an toàn của pyautogui nếu cần, nhưng ở đây ta không click
pyautogui.PAUSE = 0.5 

# Cấu hình vùng chứa các nút bấm Pokéball trên màn hình Discord của bạn
# Hãy thay đổi các con số này cho khớp với tọa độ màn hình của bạn
BALL_REGION = (450, 784, 651, 153)  

# Danh sách các loại bóng cần quét để kiểm tra
BALL_TYPES = {
    "Greatball": "greatball.png",
    "Ultraball": "ultraball.png",
    "Pokéball": "pokeball.png",
    "Masterball": "masterball.png",
    "Premierball": "premierball.png"
}

def test_mouse_movement():
    print("Script KIỂM TRA DI CHUYỂN sẽ chạy sau 5 giây.")
    print("Hãy mở sẵn màn hình Discord có hiển thị các nút chọn bóng!")
    time.sleep(5)
    
    print("\n--- BẮT ĐẦU QUÉT VÀ DI CHUYỂN CHUỘT ---")
    
    # Duyệt qua từng loại bóng để kiểm tra xem có nhận diện đúng không
    for ball_name, ball_img in BALL_TYPES.items():
        print(f"\n[Quét] Đang tìm vị trí của: {ball_name}...")
        
        try:
            # Tìm hình ảnh quả bóng trong vùng giới hạn
            ball_location = pyautogui.locateOnScreen(
                ball_img, 
                region=BALL_REGION, 
                confidence=0.95
            )
            
            if ball_location is not None:
                # Lấy tọa độ tâm của quả bóng đó
                ball_center = pyautogui.center(ball_location)
                print(f"✅ Tìm thấy {ball_name} tại tọa độ: {ball_center}")
                
                # Di chuyển chuột đến vị trí đó (duration từ 0.6 đến 1.0 giây để bạn kịp nhìn)
                move_duration = random.uniform(0.1, 0.3)  # Thời gian di chuyển chuột ngẫu nhiên để trông tự nhiên hơn
                print(f"-> Đang rê chuột vào {ball_name} (mất {move_duration:.2f}s)...")
                
                pyautogui.moveTo(ball_center.x, ball_center.y, duration=move_duration)
                
                # Dừng lại tại đó 1.5 giây để bạn quan sát xem con trỏ chuột có chỉ đúng tâm nút không
                time.sleep(0.3)
                
            else:
                print(f"❌ Không tìm thấy quả {ball_name} nào trong vùng quét.")
                
        except Exception as e:
            print(f"Lỗi khi quét {ball_name}: {e}")
            
    print("\n=========================================")
    print("Quá trình kiểm tra hoàn tất!")
    print("Nếu chuột di chuyển chuẩn xác vào từng nút, nghĩa là ảnh mẫu và tọa độ REGION của bạn đã hoàn hảo.")

if __name__ == "__main__":
    test_mouse_movement()