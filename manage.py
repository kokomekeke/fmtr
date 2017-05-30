from flask_script import Manager
from app.models import db
from app.kernel import Kernel

kernel = Kernel("config.DevConfig")
app = kernel.app

manager = Manager(app)

manager.add_command("run", kernel.run())


@manager.shell
def make_shell_context():
    """
    Creates a python REPL with several default imports
    in the context of the app
    """
    return dict(app=app, db=db)

if __name__ == "__main__":
    manager.run()
