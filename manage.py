import logging
import os
from flask_script import Manager
from flask_migrate import MigrateCommand

import fmeter
from fmeter.exceptions import ApplicationException

from fmeter.commands import (
    static_commands,
    babel_commands,
    debug_commands,
    test_commands,
    build_commands
)


manager = Manager(fmeter.flask_app)
manager.add_command('runserver', fmeter.server)
manager.add_command('shell', fmeter.shell)
manager.add_command('dbseed', fmeter.dbseed)
manager.add_command('db', MigrateCommand)
manager.add_command('static', static_commands)
manager.add_command('babel', babel_commands)
manager.add_command('debug', debug_commands)
manager.add_command('test', test_commands)
manager.add_command('build', build_commands)


if __name__ == "__main__":
    with open("process.pid", "w", encoding="utf-8") as id_container:
        id_container.write(str(os.getpid()) + "\n")
        try:
            manager.run()
        except ApplicationException as e:
            logging.error(str(e.cause))
            logging.fatal(str(e))
