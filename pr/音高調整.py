import os
import librosa
import soundfile as sf

input_dir = r"C:\Users\USER\Desktop\整批音高調整\re_all_test(48000HZ)\re_all_test(48000HZ)\non_falling"
output_dir = r"C:\Users\USER\Desktop\整批音高調整\test\non_falling"
n_steps = 3

os.makedirs(output_dir, exist_ok=True)

for filename in os.listdir(input_dir):
    if filename.endswith(".wav"):
        filepath = os.path.join(input_dir, filename)
        y, sr = librosa.load(filepath, sr=None)

        pitched_y = librosa.effects.pitch_shift(y, sr=sr, n_steps=n_steps)

        new_name = os.path.splitext(filename)[0] + "_pitch.wav"
        out_path = os.path.join(output_dir, new_name)
        sf.write(out_path, pitched_y, sr)
        print(f"✅ 已儲存：{new_name}")
