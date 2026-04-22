import cv2
import matplotlib.pyplot as plt

# 讀取自己的圖片
img = cv2.imread("strawberry 05.jpg")

if img is None:
    print("圖片讀取失敗")
    exit()

img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
blur = cv2.GaussianBlur(gray, (5, 5), 0)

adaptive_result = cv2.adaptiveThreshold(
    blur,
    255,
    cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
    cv2.THRESH_BINARY,
    11,
    2
)

plt.figure(figsize=(10, 4))

plt.subplot(1, 2, 1)
plt.title("Original")
plt.imshow(img_rgb)
plt.axis("off")

plt.subplot(1, 2, 2)
plt.title("Adaptive Segmentation")
plt.imshow(adaptive_result, cmap="gray")
plt.axis("off")

plt.tight_layout()
plt.show()