from flask import render_template, Blueprint, redirect, url_for, flash
from app.models import db_session, Equipment
from app.forms.equipment import EquipmentForm
from app import kernel
from slugify import slugify

blueprint = Blueprint(
    'workstation_settings.equipment',
    __name__,
    template_folder='../templates'
)


@blueprint.route("/workstation-settings/equipment", methods=['GET'])
def index():
    equipments = Equipment.query.all()
    return render_template('workstation_settings/equipment/index.html', equipments=equipments)


@blueprint.route("/workstation-settings/equipment/create", methods=['GET'])
def create_get():
    equipment = Equipment()
    equipment.workstation_id = kernel().workstation.id
    form = EquipmentForm(obj=equipment)
    return render_template('workstation_settings/equipment/create.html', equipment=equipment, form=form)


@blueprint.route("/workstation-settings/equipment", methods=['POST'])
def store():
    equipment = Equipment()
    equipment.workstation_id = kernel().workstation.id

    form = EquipmentForm()

    if not form.validate():
        return render_template('workstation_settings/equipment/create.html', equipment=equipment, form=form)

    form.populate_obj(equipment)
    equipment.slug = slugify(equipment.name, separator='_')

    db_session.add(equipment)
    db_session.commit()

    flash('Antenna was saved successfully', 'success')

    return redirect(url_for('workstation_settings.antenna.index'))
