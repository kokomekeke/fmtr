from flask_script import Manager
import app
import sys

manager = Manager(app.flask_app)

manager.add_command("runserver", app.server)
manager.add_command("shell", app.shell)

if __name__ == "__main__":
    manager.run()
