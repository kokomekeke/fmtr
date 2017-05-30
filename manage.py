#!/usr/bin/env
from flask.ext.script import Manager
from models import db
from __init__ import create_app

app = create_app("config.DevConfig")
manager = Manager(app)

@manager.shell
def make_shell_context():
    """
    Creates a python REPL with several default imports
    in the context of the app
    """
    return dict(app=app, db=db)

if __name__ == "__main__":
    manager.run()
