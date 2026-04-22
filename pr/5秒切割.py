import sounddevice as sd
import soundfile as sf
import os

# 基本參數
chunk_seconds = 5
sample_rate = 44100
channels = 1
output_dir = r"C:\wsl_share\chunks"
os.makedirs(output_dir, exist_ok=True)

print("開始錄音，每 5 秒儲存一次（按 Ctrl+C 停止）")

i = 0
try:
    while True:
        print(f"\n🎙 錄製 chunk_{i}.wav ...")
        recording = sd.rec(int(chunk_seconds * sample_rate), samplerate=sample_rate, channels=channels)
        sd.wait()
        filename = os.path.join(output_dir, f"chunk_{i}.wav")
        sf.write(filename, recording, sample_rate)
        print(f"✅ 已儲存: {filename}")
        i += 1

except KeyboardInterrupt:
    print("\n⛔ 錄音中止")
