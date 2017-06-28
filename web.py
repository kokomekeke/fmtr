import time
import sys
import os
from cefpython3 import cefpython as cef
from urllib import request, error
import subprocess

WEB_URL = "http://127.0.0.1:5000"

def main():
    running = True
    try:
        with request.urlopen(WEB_URL) as response:
            if response.getcode() != 200:
                running = False
    except error.URLError as e:
        running = False

    if not running:
        subprocess.Popen([
            ".env\\Scripts\\pythonw.exe",
            "manage.py",
            "runserver",
            "--env=development",
            "--workstation=tarnok"
        ])
        time.sleep(2)

    window_info = cef.WindowInfo()



    sys.excepthook = cef.ExceptHook  # To shutdown all CEF processes on error
    cef.Initialize()
    cef.CreateBrowserSync(url=WEB_URL,
                          window_title="FMeter")
    cef.MessageLoop()
    cef.Shutdown()


if __name__ == '__main__':
    main()