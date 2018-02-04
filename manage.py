import coloredlogs
import logging

from flask import Flask

from app import Server, DbSeeder, Shell

coloredlogs.install(
    level=logging.DEBUG,
    fmt='[%(asctime)s] %(processName)s:%(threadName)s %(levelname)s in %(module)s.%(funcName)s.%(lineno)s: %(message)s'
)

import os

import flask_script
from flask_migrate import MigrateCommand

import app
from app.exceptions import ApplicationException


class KernelRegistry:
    # TODO: csak szemeteli a logot, maximum külön file-ba, a debug log csatorna is használható.
    # print("kernel registry class")
    commands = {}
    current_kernel = None

    def set_current_kernel(self, _kernel):
        self.current_kernel = _kernel

    def get_current_kernel(self):
        return self.current_kernel


kernel_registry = KernelRegistry()


def kernel():
    global kernel_registry
    return kernel_registry.get_current_kernel()


# Add main logger file, from debug log.
flask_app = Flask(__name__)
from logging.handlers import RotatingFileHandler

file_handler = RotatingFileHandler('logs/python.log', maxBytes=1024 * 1024 * 100, backupCount=20)
file_handler.setLevel(logging.DEBUG)
flask_app.logger.setLevel(logging.DEBUG)
flask_app.logger.addHandler(file_handler)

# Fmeter package add to logging
fmeter_logger = logging.getLogger('fmeter')
fmeter_logger.setLevel(logging.DEBUG)
flask_app.logger.addHandler(fmeter_logger)
# SQL Alchemy logger add to logging
flask_app.logger.addHandler(logging.getLogger('sqlalchemy'))

# flask_app.logger.info("initing flask app")
server = Server(flask_app, kernel_registry)
dbseed = DbSeeder(flask_app, kernel_registry)
shell = Shell(flask_app, kernel_registry, make_context=lambda: dict(flask_app=flask_app))

manager = flask_script.Manager(flask_app)
# app.flask_app.config['SQLALCHEMY_DATABASE_URI'] ='postgresql://fmeter:qwe123@localhost/fmeter'
# app.flask_app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] =False
# db  = SQLAlchemy(app.flask_app)
# migrate = Migrate(app.flask_app, db=db)
manager.add_command("runserver", server)
manager.add_command("shell", shell)
manager.add_command("dbseed", dbseed)
manager.add_command("db", MigrateCommand)

if __name__ == "__main__":
    with open("process.pid", "w", encoding="utf-8") as id_container:
        id_container.write(str(os.getpid()) + "\n")
        try:
            manager.run()
        except ApplicationException as e:
            logging.error(str(e.cause))
            logging.fatal(str(e))
