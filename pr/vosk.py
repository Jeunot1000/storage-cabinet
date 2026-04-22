import json
import queue
import time
import os

import pygame
import sounddevice as sd
from vosk import Model, KaldiRecognizer

# 如果你有安裝 opencc，就打開下面這兩行
USE_OPENCC = True
if USE_OPENCC:
    from opencc import OpenCC


# =========================
# 基本設定
# =========================
AUDIO_FILE = "alert.wav"
MODEL_PATH = "vosk-model-small-cn-0.22"

SAMPLE_RATE = 16000
CHANNELS = 1
BLOCK_SIZE = 8000   # 每次收進來的音訊大小

STOP_KEYWORDS = [
    "我沒事", "沒事",      # 繁體
    "我没事", "没事",      # 簡體
    "好了", "不用了"
]

# 是否將 Vosk 簡體輸出轉成繁體
CONVERT_TO_TRADITIONAL = True


# =========================
# 警報播放器
# =========================
class AlarmPlayer:
    def __init__(self, audio_file: str):
        self.audio_file = audio_file
        self._playing = False

        try:
            pygame.mixer.init()
            pygame.mixer.music.load(self.audio_file)
        except Exception as e:
            raise RuntimeError(f"無法初始化或載入音訊檔 {self.audio_file}：{e}")

    def start(self):
        if not self._playing:
            pygame.mixer.music.play(-1)   # 無限循環
            self._playing = True
            print("警報開始播放")

    def stop(self):
        if self._playing:
            pygame.mixer.music.stop()
            self._playing = False
            print("警報已停止")

    def is_playing(self) -> bool:
        return self._playing


# =========================
# Vosk 語音辨識控制器
# =========================
class VoiceStopControllerVosk:
    def __init__(self, model_path: str, device_index=None):
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"找不到模型資料夾：{model_path}")

        self.device_index = device_index
        self.audio_queue = queue.Queue()
        self.stop_requested = False

        self.model = Model(model_path)
        self.recognizer = KaldiRecognizer(self.model, SAMPLE_RATE)

        self.cc = None
        if USE_OPENCC and CONVERT_TO_TRADITIONAL:
            self.cc = OpenCC("s2t")

    def audio_callback(self, indata, frames, time_info, status):
        if status:
            print(f"音訊狀態：{status}")
        self.audio_queue.put(bytes(indata))

    def normalize_text(self, text: str) -> str:
        text = text.strip()

        if self.cc is not None:
            text = self.cc.convert(text)

        return text

    def contains_stop_keyword(self, text: str) -> bool:
        return any(keyword in text for keyword in STOP_KEYWORDS)

    def listen_for_stop_command(self):
        print("麥克風已開啟")
        print("請說『我沒事』來停止警報")
        print("-" * 40)

        try:
            with sd.RawInputStream(
                samplerate=SAMPLE_RATE,
                blocksize=BLOCK_SIZE,
                device=self.device_index,
                dtype="int16",
                channels=CHANNELS,
                callback=self.audio_callback
            ):
                print("開始離線語音辨識中...")
                print("-" * 40)

                while not self.stop_requested:
                    data = self.audio_queue.get()

                    # AcceptWaveform=True 代表一句較完整的語音片段結束
                    if self.recognizer.AcceptWaveform(data):
                        start_time = time.time()

                        result = json.loads(self.recognizer.Result())
                        raw_text = result.get("text", "").strip()

                        end_time = time.time()
                        elapsed_time = end_time - start_time

                        if raw_text:
                            display_text = self.normalize_text(raw_text)

                            print("=" * 40)
                            print(f"原始辨識結果：{raw_text}")
                            if display_text != raw_text:
                                print(f"轉換後文字：{display_text}")
                            else:
                                print(f"語音轉換結果：{display_text}")
                            print(f"辨識耗時：{elapsed_time:.3f} 秒")
                            print("=" * 40)

                            if self.contains_stop_keyword(raw_text) or self.contains_stop_keyword(display_text):
                                print("偵測到停止關鍵字")
                                self.stop_requested = True
                                break

                    else:
                        # 部分辨識結果（即時顯示，可選）
                        partial_result = json.loads(self.recognizer.PartialResult())
                        partial_text = partial_result.get("partial", "").strip()

                        if partial_text:
                            display_partial = self.normalize_text(partial_text)
                            print(f"即時辨識中：{display_partial}", end="\r")

        except Exception as e:
            print(f"語音辨識發生錯誤：{e}")


# =========================
# 顯示可用麥克風
# =========================
def show_microphones():
    print("可用輸入裝置：")
    devices = sd.query_devices()
    valid_input_devices = []

    for i, device in enumerate(devices):
        if device["max_input_channels"] > 0:
            valid_input_devices.append(i)
            print(f"{i}: {device['name']}")

    print("-" * 40)
    return valid_input_devices


# =========================
# 主程式
# =========================
def main():
    print("Vosk 離線語音停止警報系統")

    input_devices = show_microphones()
    if not input_devices:
        print("找不到可用的輸入裝置")
        return

    user_input = input("請輸入麥克風編號（Enter = 預設）：").strip()

    if user_input:
        try:
            device_index = int(user_input)
        except ValueError:
            print("請輸入正確的數字")
            return
    else:
        device_index = None

    try:
        alarm = AlarmPlayer(AUDIO_FILE)
        voice_controller = VoiceStopControllerVosk(
            model_path=MODEL_PATH,
            device_index=device_index
        )

        alarm.start()
        voice_controller.listen_for_stop_command()

        if voice_controller.stop_requested:
            alarm.stop()
            print("系統結束")
        else:
            print("未收到停止指令，停止警報")
            alarm.stop()

    except KeyboardInterrupt:
        print("\n使用者中斷程式")
        try:
            alarm.stop()
        except Exception:
            pass

    except Exception as e:
        print(f"程式錯誤：{e}")
        try:
            alarm.stop()
        except Exception:
            pass


if __name__ == "__main__":
    main()