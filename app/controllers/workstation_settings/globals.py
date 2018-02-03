from flask import render_template, Blueprint, redirect, url_for, flash,current_app
from app.models import db_session, Global, Userek, Antenna
from app.forms.globals import GlobalsForm
from app import kernel


blueprint = Blueprint(
    'workstation_settings.globals',
    __name__,
    template_folder='../templates'
)

@blueprint.route("/workstation-settings/globals", methods=['GET'])
def index():
    globals = Global.query.all()
    return render_template('workstation_settings/globals/index.html', globals=globals)


@blueprint.route("/workstation-settings/globals/create", methods=['GET'])
def create_get():
    globals = Global()
    form = GlobalsForm()
    return render_template('workstation_settings/globals/create.html',
                           globals=globals,
                           form=form)


@blueprint.route("/workstation-settings/globals/<int:id>/edit", methods=['GET'])
def edit(id):
    globals = Global.query.get(id)
    form = GlobalsForm(obj=globals)
    current_app.logger.info("GLOBALIS",globals.name,globals.k_factor)
    form.populate_obj(globals)
    if  form.validate():
        return render_template('workstation_settings/globals/create.html', globals=globals, form=form)

    return render_template('workstation_settings/globals/edit.html',
                           globals=globals,
                           form=form)


@blueprint.route("/workstation-settings/globals", methods=['POST'])
def store():
    globals = Global()
    globals.workstation_id = kernel().workstation.id

    form = GlobalsForm()

    if not form.validate():
        return render_template('workstation_settings/globals/create.html', globals=globals, form=form)

    form.populate_obj(globals)
    db_session.add(globals)
    db_session.commit()

    flash('Global was saved successfully', 'success')

    return redirect(url_for('workstation_settings.globals.index'))


@blueprint.route("/workstation-settings/globals/<int:id>", methods=['POST'])
def update(id):
    globals = Global.query.get(id)
    form = GlobalsForm()

    if not form.validate():
        return render_template('workstation_settings/globals/edit.html', globals=globals, form=form)

    form.populate_obj(globals)
    db_session.commit()

    flash('Global was saved successfully', 'success')

    return redirect(url_for('workstation_settings.globals.index'))


@blueprint.route("/workstation-settings/globals/<int:id>", methods=['GET'])
def show(id):
    globals = Global.query.get(id)

    return render_template('workstation_settings/globals/view.html', globals=globals)


@blueprint.route("/workstation-settings/globals/<int:id>", methods=['DELETE'])
def delete(id):
    globals =Global.query.get(id)
    db_session.delete(globals)
    db_session.commit()

    flash('Global was deleted successfully', 'success')

    return redirect(url_for('workstation_settings.globals.index'))