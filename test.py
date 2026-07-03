from audio import AudioBeat
import time

audio = AudioBeat()

audio.start()

while True:

    print(audio.get_level())

    time.sleep(0.1)