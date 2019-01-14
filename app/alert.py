import wave
import time
import os

import pyaudio

from flask import current_app


AUDIO_ALERTS_BASE_PATH = './app/media/audio_alerts/'
DEFAULT_ALERT_FILE = 'measure-sound.wav'


class AlertPlayer(pyaudio.PyAudio):
    """
        Usage:
            1. Put your alert file into the :base_path
            2. create a AlertPlayer instance 

                eg.:
                alerter = AlertPlayer(base_path="/media/other_alerts")

                    (you can provide different base_path)
                    This is where the class looks for the .wav files.

            3. call the instance with the file name

                alerter("example.wav")

            * 4. Use play_alert function defiened below.
    """
    def __init__(self, base_path=AUDIO_ALERTS_BASE_PATH):
        super(AlertPlayer, self).__init__()
        self.base_path = base_path
        self.chunk_size = 1024

        self.audio_file = None
        self.stream = None
        self.process = None

    def __call__(self, filename=DEFAULT_ALERT_FILE):
        """
            :alert_filename alert filename to play 
                ( eg. measure-sound.wav )
                if not provided then default is used
        """
        if current_app.config['ALERTS']:
            current_app.logger.info("Playing alert %s " % filename)
            self.load_file(filename)

            self.open_stream()
            self.play_stream()
            
            self.terminate()

    def load_file(self, filename):
        fpath = os.path.abspath(self.base_path+filename)
        self.audio_file = wave.open(fpath, "rb")

    def open_stream(self):
        self.stream = self.open(format=self.get_format_from_width(self.audio_file.getsampwidth()),
                                channels=self.audio_file.getnchannels(),
                                rate=self.audio_file.getframerate(),
                                output=True,
                                stream_callback=self.callback)

    def callback(self, in_data, frame_count, time_info, status):
        data = self.audio_file.readframes(frame_count)
        return (data, pyaudio.paContinue)

    def play_stream(self):
        self.stream.start_stream()
        while self.stream.is_active():
           time.sleep(0.1)

    def terminate(self):
        self.stream.stop_stream()
        self.stream.close()
        super(AlertPlayer, self).terminate()


def play_alert(*args, **kwargs):
    """
        Wrapper for the AlertPlayer class so that you can use it in a single line.
        eg.: 
            from app.alert import play_alert

            play_alert('over.wav')
    """
    player = AlertPlayer()
    player(*args, **kwargs)
