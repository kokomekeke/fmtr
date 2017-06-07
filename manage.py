from flask_script import Manager
import app

manager = Manager(app.flask_app)

manager.add_command("runserver", app.server)
manager.add_command("shell", app.shell)
manager.add_command("dbseed", app.dbseed)

if __name__ == "__main__":
    manager.run()
