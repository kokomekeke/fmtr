from flask import render_template, Blueprint, redirect, url_for, flash, current_app
from flask_login import current_user

from app.models import Equipment, db_session, User, Role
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
    user = current_user

    # equipments = User.query.filter_by(
    #     id=user.id
    # ).join(User.roles).join(Role.equipments).filter_by(
    #     workstation_id=kernel().workstation.id
    # ).all()
    equipments = Equipment.query.filter_by(
        workstation_id=kernel().workstation.id
    ).join(Equipment.roles).join(Role.users).filter_by(
        id=user.id
    ).all()
    kernel().app.logger.info('Index equipments on workstation[slug=%s] as user[username=%s], result count: %d' % (
        kernel().workstation.slug,
        current_user.username,
        len(equipments)
    ))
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

    db_session.commit()
    db_session.flush()
    if not form.validate():
        return render_template('workstation_settings/equipment/create.html', equipment=equipment, form=form)

    form.populate_obj(equipment)

    flash('Equipment was saved successfully', 'success')

    return redirect(url_for('workstation_settings.equipment.index'))


@blueprint.route("/workstation-settings/equipment/<int:id>", methods=['GET'])
def show(id):
    equipment = Equipment.query.get(id)

    return render_template('workstation_settings/equipment/view.html', equipment=equipment)


@blueprint.route("/workstation-settings/equipment/<int:id>", methods=['DELETE'])
def delete(id):
    equipment = Equipment.query.get(id)
    db_session.delete(equipment)
    db_session.commit()

    flash('Equipment was deleted successfully', 'success')

    return redirect(url_for('workstation_settings.equipment.index'))


@blueprint.route("/workstation-settings/equipment/<int:id>/edit", methods=['GET'])
def edit(id):
    equipment = Equipment.query.get(id)
    form = EquipmentForm(obj=equipment)

    return render_template('workstation_settings/equipment/edit.html', equipment=equipment, form=form)


@blueprint.route("/workstation-settings/equipment/<int:id>", methods=['POST'])
def update(id):
    equipment = Equipment.query.get(id)
    form = EquipmentForm()

    if not form.validate():
        return render_template('workstation_settings/equipment/edit.html', equipment=equipment, form=form)

    form.populate_obj(equipment)

    db_session.commit()
    db_session.flush()

    flash('Equipment was saved successfully', 'success')

    return redirect(url_for('workstation_settings.equipment.index'))
