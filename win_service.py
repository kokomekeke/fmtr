"""
Command line tool to controll fmeter web server on Windows
"""
import argparse
from urllib import request, error
import subprocess

WEB_URL = "http://127.0.0.1:5000"

def start_server():
    """
    Starts server
    """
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

def kill_server():
    """
    Read process from process.id, and kill process by id
    """
    with open("process.id", "r", encoding="utf-8") as id_container:
        process_id = id_container.read().strip()
        if process_id is not None:
            subprocess.call([
                "taskkill",
                "/F",
                "/pid",
                process_id
            ])
        #print(process_id)
        
parser = argparse.ArgumentParser()
parser.add_argument("--start", help="start web server if it has not work already")
parser.add_argument("--kill", help="kill web server if it has process id")
args = parser.parse_args()

if args.start:
    start_server()
elif args.kill:
    kill_server()
