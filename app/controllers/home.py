from flask import render_template, Blueprint
import app
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger


blueprint = Blueprint(
    'home',
    __name__,
    template_folder='../templates'
)


def sched():
    print("sdf")


@blueprint.route("/")
def index():
    scheduler = app.kernel().service('scheduler')  # type: BackgroundScheduler
    job = scheduler.add_job(sched, 'interval', seconds=2)

    return render_template("home/index.html")
