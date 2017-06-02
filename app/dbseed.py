from app import *
from app.kernel import Kernel

flask_app = Flask(__name__)
kernel = Kernel(flask_app, "config.DevConfig", kernel_registry)
kernel_registry.set_current_kernel(kernel)

from app.models import Workstation

db = kernel.service('db')  # type: SQLAlchemy

db.create_all()

ws_tarnok = Workstation()
ws_tarnok.name = 'TARNOK'
ws_tarnok.latitude = '49.4234234'
ws_tarnok.longitude = '37.3423'

db.session.add(ws_tarnok)
db.session.commit()

db.session.close()
