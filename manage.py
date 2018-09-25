import signal
import sys
import logging
import os
import flask_script
from flask_migrate import MigrateCommand

import app
from app.exceptions import ApplicationException

def signal_term_handler(signal, frame):
    print('got SIGTERM')
    app.kernel().shutdown()
    sys.exit(0)


def signal_term_handler(signal, frame):
    print('got SIGTERM')
    app.kernel().shutdown()
    sys.exit(0)

signal.signal(signal.SIGTERM, signal_term_handler)
# TODO: rá kell nézni, miért nincs a SIKILL benne
# signal.signal(signal.SIGKILL, signal_term_handler)
signal.signal(signal.SIGINT, signal_term_handler)

# coloredlogs.install(
#     level=logging.DEBUG,
#     fmt='[%(asctime)s] %(processName)s:%(threadName)s[%(thread)s] %(levelname)s in %(module)s.%(funcName)s.%(lineno)s: %(message)s'
# )

manager = flask_script.Manager(app.flask_app)
manager.add_command("runserver", app.server)
manager.add_command("shell", app.shell)
manager.add_command("dbseed", app.dbseed)
manager.add_command("db", MigrateCommand)





if __name__ == "__main__":
    with open("process.pid", "w", encoding="utf-8") as id_container:
        id_container.write(str(os.getpid()) + "\n")
        try:
            manager.run()
        except ApplicationException as e:
            logging.error(str(e.cause))
            logging.fatal(str(e))
