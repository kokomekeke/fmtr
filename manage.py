
import flask_script
import app
import os
#from flask_migrate import  Migrate,MigrateCommand
from app import kernel
manager = flask_script.Manager(app.flask_app)

manager.add_command("runserver", app.server)
manager.add_command("shell", app.shell)
manager.add_command("dbseed", app.dbseed)
if __name__ == "__main__":
    with open("process.id", "w", encoding="utf-8") as id_container:
        id_container.write(str(os.getpid()) + "\n")
    manager.run()
    

