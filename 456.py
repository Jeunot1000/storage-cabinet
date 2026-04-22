import cv2
import matplotlib.pyplot as plt

# =========================
# 1. 讀取影像
# =========================
img = cv2.imread("strawberry 05.jpg")

if img is None:
    print("❌ 圖片讀取失敗")
    exit()

# OpenCV是BGR，要轉RGB給matplotlib顯示
img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

# =========================
# 2. 轉灰階
# =========================
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# =========================
# 3. 模糊處理
# =========================
blur = cv2.GaussianBlur(gray, (5, 5), 0)

# =========================
# 4. 適應性分割
# =========================
# 方法1：Mean
adaptive_mean = cv2.adaptiveThreshold(
    blur,
    255,
    cv2.ADAPTIVE_THRESH_MEAN_C,
    cv2.THRESH_BINARY,
    11,  # block size
    2    # 常數C
)

# 方法2：Gaussian
adaptive_gaussian = cv2.adaptiveThreshold(
    blur,
    255,
    cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
    cv2.THRESH_BINARY,
    11,
    2
)

# =========================
# 5. 顯示結果
# =========================
plt.figure(figsize=(12, 8))

plt.subplot(2,2,1)
plt.title("Original")
plt.imshow(img_rgb)
plt.axis("off")

plt.subplot(2,2,2)
plt.title("Gray")
plt.imshow(gray, cmap='gray')
plt.axis("off")

plt.subplot(2,2,3)
plt.title("Adaptive Mean")
plt.imshow(adaptive_mean, cmap='gray')
plt.axis("off")

plt.subplot(2,2,4)
plt.title("Adaptive Gaussian")
plt.imshow(adaptive_gaussian, cmap='gray')
plt.axis("off")

plt.tight_layout()
plt.show()