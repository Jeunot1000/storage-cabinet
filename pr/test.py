import time
import pygame
import speech_recognition as sr

# =========================
# 基本設定
# =========================
AUDIO_FILE = "alert.wav"
STOP_KEYWORDS = ["我沒事", "沒事", "好了", "不用了"]
LANGUAGE = "zh-TW"
LISTEN_TIMEOUT = 5
PHRASE_TIME_LIMIT = 4


class AlarmPlayer:
    def __init__(self, audio_file: str):
        self.audio_file = audio_file
        self._playing = False

        pygame.mixer.init()
        pygame.mixer.music.load(self.audio_file)

    def start(self):
        if not self._playing:
            pygame.mixer.music.play(-1)
            self._playing = True
            print("警報開始播放")

    def stop(self):
        if self._playing:
            pygame.mixer.music.stop()
            self._playing = False
            print("警報已停止")


class VoiceStopController:
    def __init__(self, device_index=None):
        self.recognizer = sr.Recognizer()
        self.device_index = device_index
        self.stop_requested = False

    def listen_for_stop_command(self):
        try:
            with sr.Microphone(device_index=self.device_index) as source:
                print("麥克風已開啟")
                print("請說『我沒事』來停止警報")

                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                print("環境噪音校正完成")
                print("-" * 40)

                while not self.stop_requested:
                    try:
                        print("等待語音輸入中...")

                        audio = self.recognizer.listen(
                            source,
                            timeout=LISTEN_TIMEOUT,
                            phrase_time_limit=PHRASE_TIME_LIMIT
                        )

                        print("語音辨識中...")

                        # =========================
                        # ⭐ 計算辨識時間（重點）
                        # =========================
                        start_time = time.time()

                        text = self.recognizer.recognize_google(
                            audio,
                            language=LANGUAGE
                        )

                        end_time = time.time()
                        elapsed_time = end_time - start_time
                        # =========================

                        print("=" * 40)
                        print(f"語音轉換結果：{text}")
                        print(f"辨識耗時：{elapsed_time:.3f} 秒")
                        print("=" * 40)

                        if any(keyword in text for keyword in STOP_KEYWORDS):
                            print("偵測到停止關鍵字")
                            self.stop_requested = True
                            break
                        else:
                            print("未偵測到停止關鍵字，繼續監聽")
                            print("-" * 40)

                    except sr.WaitTimeoutError:
                        print("一段時間內沒有人說話")

                    except sr.UnknownValueError:
                        print("語音無法辨識")

                    except sr.RequestError as e:
                        print(f"語音服務錯誤：{e}")
                        break

        except OSError as e:
            print(f"麥克風錯誤：{e}")


def show_microphones():
    names = sr.Microphone.list_microphone_names()
    print("可用麥克風裝置：")

    for i, name in enumerate(names):
        print(f"{i}: {name}")

    print("-" * 40)
    return names


def main():
    print("語音停止警報系統")

    mic_names = show_microphones()
    if not mic_names:
        return

    user_input = input("請輸入麥克風編號（Enter = 預設）：").strip()
    device_index = int(user_input) if user_input else None

    alarm = AlarmPlayer(AUDIO_FILE)
    voice_controller = VoiceStopController(device_index=device_index)

    alarm.start()
    voice_controller.listen_for_stop_command()

    if voice_controller.stop_requested:
        alarm.stop()
        print("系統結束")
    else:
        alarm.stop()


if __name__ == "__main__":
    main()