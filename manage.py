import logging
from logging.config import dictConfig
import coloredlogs
from flask import current_app

from app.exceptions import ApplicationException

dictConfig({
    'version': 1,
    'formatters': {
        'default': {
            'format': '[%(asctime)s] %(levelname)s in %(module)s: %(message)s',
        }
    },
    'handlers': {
        'wsgi': {
            'class': 'logging.StreamHandler',
            # 'stream': 'ext://flask.logging.wsgi_errors_stream',
            'formatter': 'default'
        }
    },
    'root': {
        'level': 'DEBUG',
        'handlers': ['wsgi']
    }
})
coloredlogs.install()

import flask_script
import app
import os
from flask_migrate import  Migrate,MigrateCommand
from app import kernel
from flask_migrate import  Migrate,MigrateCommand
from flask_sqlalchemy import SQLAlchemy
manager = flask_script.Manager(app.flask_app)
app.flask_app.config['SQLALCHEMY_DATABASE_URI'] ='postgresql://fmeter:qwe123@localhost/fmeter'
app.flask_app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] =False
db  = SQLAlchemy(app.flask_app)
migrate = Migrate(app.flask_app, db=db)
manager.add_command("runserver", app.server)
manager.add_command("shell", app.shell)
manager.add_command("dbseed", app.dbseed)
manager.add_command("db", MigrateCommand)

if __name__ == "__main__":
    with open("process.id", "w", encoding="utf-8") as id_container:
        id_container.write(str(os.getpid()) + "\n")
        try:
            manager.run()
        except ApplicationException as e:
            logging.fatal(str(e))
