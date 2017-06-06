from app import *
from app.kernel import Kernel

flask_app = Flask(__name__)
kernel = Kernel(flask_app, "config.DevConfig", kernel_registry)
kernel_registry.set_current_kernel(kernel)

from app.models import Workstation, Equipment

db = kernel.service('db')  # type: SQLAlchemy

db.create_all()

ws_tarnok = Workstation()
ws_tarnok.id = 1
ws_tarnok.name = 'TARNOK'
ws_tarnok.latitude = '49.4234234'
ws_tarnok.longitude = '37.3423'

db.session.add(ws_tarnok)
db.session.commit()

eq_narda = Equipment()
eq_narda.id = 1
eq_narda.workstation_id = ws_tarnok.id
eq_narda.name = 'RohdeSchwarz'
eq_narda.k_factor = 10
eq_narda.ip_addr = '10.0.2.6'
eq_narda.port = '55555'

db.session.add(eq_narda)
db.session.commit()

db.session.close()
