from flask_script import Manager
from app.models import db
import app

_app = app.app

manager = Manager(_app)

manager.add_command("run", app.kern.run())


@manager.shell
def make_shell_context():
    """
    Creates a python REPL with several default imports
    in the context of the app
    """
    return dict(app=_app, db=db)

if __name__ == "__main__":
    manager.run()
