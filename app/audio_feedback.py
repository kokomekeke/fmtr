from pyaudio import PyAudio
import wave


class AudioPlayer(PyAudio):
    def __init__(self):
        self.chunk=1024
        self.audio_file = None
        self.base_path = './app/static/audio_alerts'
        self.alerts = { 'meas_started': 'measure_sound.wav' },



    def play_alert(self):

    def load_file(self, alert=None):
        self.audio_file = wave.open(alert, "rb")



#open a wav format music
f = wave.open(r"/usr/share/sounds/alsa/Rear_Center.wav","rb")
#instantiate PyAudio

#open stream
stream = p.open(format = p.get_format_from_width(f.getsampwidth()),
                channels = f.getnchannels(),
                rate = f.getframerate(),
                output = True)

#read data
data = f.readframes(chunk)

#play stream
while data:
    stream.write(data)
    data = f.readframes(chunk)

#stop stream
stream.stop_stream()
stream.close()

#close PyAudio
p.terminate()