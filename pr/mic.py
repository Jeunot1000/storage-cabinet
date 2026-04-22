import sounddevice as sd
from scipy.io.wavfile import write

fs = 16000      # 取樣率
seconds = 5     # 錄音秒數

print("開始錄音 5 秒...")
audio = sd.rec(int(seconds * fs), samplerate=fs, channels=1, dtype="int16")
sd.wait()
print("錄音完成，已存成 test_mic.wav")

write("test_mic.wav", fs, audio)