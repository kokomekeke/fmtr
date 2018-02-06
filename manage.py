import logging

import coloredlogs
from flask import Flask

from app import Server, DbSeeder, Shell

coloredlogs.install(
    level=logging.DEBUG,
    fmt='[%(asctime)s] %(processName)s:%(threadName)s[%(thread)s] %(levelname)s in %(module)s.%(funcName)s.%(lineno)s: %(message)s'
)

import os

import flask_script
from flask_migrate import MigrateCommand

import app
from app.exceptions import ApplicationException







# flask_app.logger.info("initing flask app")






manager = flask_script.Manager(app.flask_app)
# app.flask_app.config['SQLALCHEMY_DATABASE_URI'] ='postgresql://fmeter:qwe123@localhost/fmeter'
# app.flask_app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] =False
# db  = SQLAlchemy(app.flask_app)
# migrate = Migrate(app.flask_app, db=db)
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
