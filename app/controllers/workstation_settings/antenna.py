from flask import render_template, Blueprint, redirect, url_for, flash,current_app
from app.models import Antenna, db_session
from app.forms.antenna import AntennaForm
from app import kernel
import logging

blueprint = Blueprint(
    'workstation_settings.antenna',
    __name__,
    template_folder='../templates'
)

@blueprint.route("/workstation-settings/antenna", methods=['GET'])
def index():
    antennas = Antenna.query.filter_by(workstation_id = kernel().workstation.id)
    print(">>some_other_method_name()")
    return render_template('workstation_settings/antenna/index.html', antennas=antennas)

@blueprint.route('/workstation-settings/globals/main.html', methods=['GET', 'POST'])
def globals_main():
    print(">>some_other_method_name()")
    return render_template('workstation_settings/globals/main.html')





@blueprint.route("/workstation-settings/antenna/create", methods=['GET'])
def create_get():
    antenna = Antenna()
    antenna.workstation_id = kernel().workstation.id
    form = AntennaForm(obj=antenna)

    return render_template('workstation_settings/antenna/create.html', antenna=antenna, form=form)


@blueprint.route("/workstation-settings/antenna/<int:id>/edit", methods=['GET'])
def edit(id):
    antenna = Antenna.query.get(id)
    form = AntennaForm(obj=antenna)
    if  form.validate():
        return render_templatecurrent_app('workstation_settings/antenna/create.html', antenna=antenna, form=form)

    return render_template('workstation_settings/antenna/edit.html', antenna=antenna, form=form)


@blueprint.route("/workstation-settings/antenna", methods=['POST'])
def store():
    antenna = Antenna()
    antenna.workstation_id = kernel().workstation.id

    form = AntennaForm()

    # if  form.validate():current_app
    #     return render_template('workstation_settings/antenna/create.html', antenna=antenna, form=form)

    form.populate_obj(antenna)
    db_session.add(antenna)
    db_session.commit()
    db_session.flush()
    db_session.refresh(antenna)
    flash('Antenna was saved successfully', 'success')

    return redirect(url_for('workstation_settings.antenna.index'))


@blueprint.route("/workstation-settings/antenna/<int:id>", methods=['POST'])
def update(id):
    antenna = Antenna.query.get(id)
    form = AntennaForm()

    if not form.validate():
        return render_template('workstation_settings/antenna/edit.html', antenna=antenna, form=form)

    form.populate_obj(antenna)
    db_session.commit()
    db_session.flush()
    db_session.refresh(antenna)
    flash('Antenna was saved successfully', 'success')

    return redirect(url_for('workstation_settings.antenna.index'))


@blueprint.route("/workstation-settings/antenna/<int:id>", methods=['GET'])
def show(id):
    antenna = Antenna.query.get(id)

    return render_template('workstation_settings/antenna/view.html', antenna=antenna)


@blueprint.route("/workstation-settings/antenna/<int:id>", methods=['DELETE'])
def delete(id):
    antenna = Antenna.query.get(id)
    db_session.delete(antenna)
    db_session.commit()

    flash('Antenna was deleted successfully', 'success')

    return redirect(url_for('workstation_settings.antenna.index'))
