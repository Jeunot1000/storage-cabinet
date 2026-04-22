import os
import shutil
import time
import torch
import torch.nn.functional as F
import numpy as np
import librosa

# 參數設定
n_mels = 128
n_fft = 2048
hop_length = 512
duration = 5
sr = 22050

# 資料夾路徑設定
input_dir = r"C:\Users\USER\Desktop\聲音切割與即時性測試\chunks"
processed_dir = r"C:\Users\USER\Desktop\聲音切割與即時性測試\判斷完"
log_file = r"C:\Users\USER\Desktop\聲音切割與即時性測試\判斷記錄.txt"

os.makedirs(processed_dir, exist_ok=True)

# 載入 PyTorch 模型
model_path = r"C:\你的模型路徑\best_model_weights.pt"  # <<== 替換成你的模型檔案路徑
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

model = torch.load(model_path, map_location=device)
model.eval()
print("✅ 模型載入完成")

# 特徵擷取
def extract_mel_spectrogram(file_path, sr, duration):
    y, _ = librosa.load(file_path, sr=sr)
    audio_duration = librosa.get_duration(y=y, sr=sr)

    if audio_duration < duration:
        total_padding = duration - audio_duration
        pad_before = int((total_padding / 2) * sr)
        pad_after = int(total_padding * sr) - pad_before
        y = np.pad(y, (pad_before, pad_after), mode='constant', constant_values=0)
    y = y[:int(duration * sr)]

    mel_spec = librosa.feature.melspectrogram(
        y=y, sr=sr, n_fft=n_fft, hop_length=hop_length, n_mels=n_mels
    )
    log_mel_spec = librosa.power_to_db(mel_spec, ref=np.max)

    fixed_frames = int(duration * sr / hop_length)
    current_frames = log_mel_spec.shape[1]
    if current_frames < fixed_frames:
        pad_before = (fixed_frames - current_frames) // 2
        pad_after = fixed_frames - current_frames - pad_before
        min_value = np.min(log_mel_spec)
        log_mel_spec = np.pad(
            log_mel_spec,
            pad_width=((0, 0), (pad_before, pad_after)),
            mode='constant',
            constant_values=min_value
        )
    elif current_frames > fixed_frames:
        log_mel_spec = log_mel_spec[:, :fixed_frames]

    return log_mel_spec

# 單檔預測
def predict_single_file(file_path):
    mel_spec = extract_mel_spectrogram(file_path, sr, duration)
    mel_spec = torch.tensor(mel_spec, dtype=torch.float32).unsqueeze(0).unsqueeze(0).to(device)
    with torch.no_grad():
        output = model(mel_spec)
        predicted_class = torch.argmax(output, dim=1).item()
    return predicted_class

# 即時判斷與記錄
print("\n🚀 開始即時音檔判斷並記錄結果...")
while True:
    files = [f for f in os.listdir(input_dir) if f.endswith(".wav")]
    for file in files:
        file_path = os.path.join(input_dir, file)
        predicted_class = predict_single_file(file_path)
        result = '摔倒聲' if predicted_class == 0 else '非摔倒聲'
        print(f"📄 {file} → 判斷結果：{result}")

        # 寫入紀錄檔
        with open(log_file, 'a', encoding='utf-8') as log:
            log.write(f"{file}\t{result}\t類別編號: {predicted_class}\n")

        # 移動檔案
        shutil.move(file_path, os.path.join(processed_dir, file))

    time.sleep(1)
