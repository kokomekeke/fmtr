import wave
import threading
import app

from pyaudio import PyAudio



class AlertPlayer(PyAudio):
    def __init__(self):
        self.chunk_size=1024
        self.audio_file = None
        self.stream = None
        self.base_path = './app/static/audio_alerts'
        """ itt kell parositan alert eleresi utat a slugal """
        self.alerts = { 'meas_started': '/measure-sound.wav' }
        super(AlertPlayer, self).__init__()

    def __call__(self, alert_name):
        if app.kernel().app.config['ALERTS']:
            thread = threading.Thread(target=self.play, args=([alert_name]))
            thread.daemon = True
            thread.start()

    """ lejatsza az audiot """
    def play(self, alert_name):
        try:
            self.load_file(self.base_path+self.alerts[alert_name])
        except KeyError:
            app.kernel().app.logger.warning("Nincs ilyen alert regisztralva.")
        self.open_stream()
        self.play_stream()
        self.terminate()

    def load_file(self, alert_path):
        self.audio_file = wave.open(alert_path, "rb")

    def open_stream(self):
        self.stream = self.open(format = self.get_format_from_width(self.audio_file.getsampwidth()),
                                channels = self.audio_file.getnchannels(),
                                rate = self.audio_file.getframerate(),
                                output = True)

    def read_data(self):
        return self.audio_file.readframes(self.chunk_size)

    def play_stream(self):
        data = self.read_data()
        while data:
            self.stream.write(data)
            data = self.audio_file.readframes(self.chunk_size)

    def terminate(self):
        self.stream.stop_stream()
        self.stream.close()
        super(AlertPlayer, self).terminate()