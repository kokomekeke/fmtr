from flask import render_template, Blueprint, request, flash, redirect, url_for, send_file
from app.models import Measure, Equipment

PER_PAGE = 10

blueprint = Blueprint(
    'measurements.measurements',
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/<string:equipment_slug>", methods=['GET'])
def index(equipment_slug):

    equipment = Equipment.query.filter(Equipment.slug == equipment_slug).first()
    measures = Measure.query.join(Equipment).filter(Equipment.id == equipment.id).all()

    return render_template('measurements/index.html', equipment=equipment, measures=measures)