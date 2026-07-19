import pyautogui
import time
import winsound
import pytesseract

# 1. Cấu hình đường dẫn phần mềm Tesseract OCR trên máy của bạn
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# 2. Cấu hình vùng quét tin nhắn trên màn hình Discord (X, Y, Chiều rộng, Chiều cao)
# Hãy thay các con số này bằng vùng tọa độ bạn đo được trên màn hình cá nhân
TEXT_REGION = (453, 461, 543, 458)  

def test_captcha_detection():
    print("=== CHƯƠNG TRÌNH KIỂM TRA PHÁT HIỆN CAPTCHA ===")
    print("Script sẽ bắt đầu quét sau 5 giây. Hãy mở sẵn màn hình Discord có hình Captcha!")
    time.sleep(5)
    
    print("\n🔍 Đang bắt đầu quét vùng chỉ định...")
    
    try:
        # Chụp ảnh vùng text đã thiết lập
        screenshot = pyautogui.screenshot(region=TEXT_REGION)
        
        # Sử dụng OCR để chuyển hình ảnh thành văn bản chữ
        print("🤖 Đang phân tích hình ảnh thành văn bản...")
        detected_text = pytesseract.image_to_string(screenshot, config='--psm 6')
        
        print("\n-----------------------------------------")
        print("[KẾT QUẢ OCR] Python đọc được đoạn chữ sau:")
        print(detected_text)
        print("-----------------------------------------")
        
        # Chuyển chữ về dạng viết thường để kiểm tra logic
        text_lower = detected_text.lower()
        
        # Kiểm tra sự xuất hiện của từ khóa nguy hiểm
        if "captcha" in text_lower or "wild captcha" in text_lower or "appeared" in text_lower:
            print("\n🚨 [THÀNH CÔNG] Hệ thống phát hiện thấy CAPTCHA!")
            print("🔊 Đang kích hoạt còi báo động kiểm tra...")
            
            # Kêu 5 tiếng pip pip để test loa
            for i in range(5):
                print(f"Hú còi lần {i+1}...")
                winsound.Beep(2500, 500)  # Tần số 2500Hz, kéo dài 400ms
                time.sleep(0.1)
                
            print("\n=> Kết luận: Logic nhận diện Captcha hoạt động TỐT.")
        else:
            print("\n❌ [THẤT BẠI] Không tìm thấy từ khóa 'Captcha' trong đoạn text quét được.")
            print("=> Gợi ý: Hãy kiểm tra lại xem vùng TEXT_REGION có bao trọn chữ không, hoặc ảnh có bị mờ không.")
            
    except Exception as e:
        print(f"\n❌ Đã xảy ra lỗi trong quá trình xử lý: {e}")
        print("Hãy chắc chắn bạn đã cài đặt Tesseract OCR trên máy và trỏ đúng đường dẫn exe.")

if __name__ == "__main__":
    test_captcha_detection()