import pyautogui
import time

print("Di chuột vào góc TRÊN-BÊN TRÁI của vùng cần quét và đợi 3 giây...")
time.sleep(3)
x1, y1 = pyautogui.position()
print(f"Góc trên trái: X={x1}, Y={y1}")

print("\nDi chuột vào góc DƯỚI-BÊN PHẢI của vùng cần quét và đợi 3 giây...")
time.sleep(3)
x2, y2 = pyautogui.position()
print(f"Góc dưới phải: X={x2}, Y={y2}")

# Tính toán Width (chiều rộng) và Height (chiều cao)
width = x2 - x1
height = y2 - y1
print(f"\n=> Vùng region của bạn sẽ là: ({x1}, {y1}, {width}, {height})")