import logging
import os
from flask_script import Manager
from flask_migrate import MigrateCommand

import app
from app.exceptions import ApplicationException


manager = Manager(app.flask_app)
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
