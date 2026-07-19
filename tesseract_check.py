import pytesseract
from PIL import Image

# 1. Khai báo đường dẫn
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

try:
    # 2. Kiểm tra phiên bản phần mềm Tesseract
    version = pytesseract.get_tesseract_version()
    print(f"🎉 Kết nối thành công! Phiên bản Tesseract hiện tại: {version}")
except Exception as e:
    print(f"❌ Lỗi cấu hình: Hãy kiểm tra lại đường dẫn cài đặt phần mềm. Chi tiết lỗi: {e}")