print('IMPORT APP.CONTROLLERS.WORKSTATION_SETTINGS.EQUIPMENT')
from flask import render_template, Blueprint, redirect, url_for, flash, current_app
from flask_login import current_user, login_required

import app
from app.models import Equipment, db_session, User, Role, EquipmentRoles
from app.forms.equipment import EquipmentForm
from app import kernel
from slugify import slugify

blueprint = Blueprint(
    'workstation_settings.equipment',
    __name__,
    template_folder='../templates'
)


@blueprint.route("/workstation-settings/equipment", methods=['GET'])
@login_required
def index():

    if app.all_view_permission.can():
        equipments = db_session.query(Equipment).filter_by(
            workstation_id=app.kernel().workstation.id
        ).all()
    else:
        equipments = db_session.query(Equipment).filter_by(
            workstation_id=app.kernel().workstation.id
        ).join(Equipment.roles).join(Role.users).filter_by(
            id=current_user.id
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
    equipment = db_session.query(Equipment).get(id)

    return render_template('workstation_settings/equipment/view.html', equipment=equipment)


@blueprint.route("/workstation-settings/equipment/<int:id>", methods=['DELETE'])
def delete(id):
    equipment = db_session.query(Equipment).get(id)
    db_session.delete(equipment)
    db_session.commit()

    flash('Equipment was deleted successfully', 'success')

    return redirect(url_for('workstation_settings.equipment.index'))


@blueprint.route("/workstation-settings/equipment/<int:id>/edit", methods=['GET'])
def edit(id):
    equipment = db_session.query(Equipment).get(id)
    form = EquipmentForm(obj=equipment)

    return render_template('workstation_settings/equipment/edit.html', equipment=equipment, form=form)


@blueprint.route("/workstation-settings/equipment/<int:id>", methods=['POST'])
def update(id):
    equipment = db_session.query(Equipment).get(id)
    form = EquipmentForm()

    if not form.validate():
        return render_template('workstation_settings/equipment/edit.html', equipment=equipment, form=form)

    form.populate_obj(equipment)

    db_session.commit()
    db_session.flush()

    flash('Equipment was saved successfully', 'success')

    return redirect(url_for('workstation_settings.equipment.index'))
