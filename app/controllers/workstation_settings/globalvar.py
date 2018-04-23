print('IMPORT APP.CONTROLLERS.WORKSTATION_SETTINGS.GLOBALVAR')
from flask import render_template, Blueprint, redirect, url_for, flash,current_app,request
from app.models import db_session, GlobalVar, User, Antenna
from app.forms.globalvar import GlobalVarForm
from app import kernel


blueprint = Blueprint(
    'workstation_settings.globalvar',
    __name__,
    template_folder='../templates'
)

@blueprint.route("/workstation-settings/globalvar", methods=['GET'])
def index():
    globalvars = GlobalVar.query.all()
    return render_template('workstation_settings/globalvar/index.html', globalvars=globalvars)


@blueprint.route("/workstation-settings/globalvar/create", methods=['GET'])
def create_get():
    globalvar = GlobalVar()
    form = GlobalVarForm()
    return render_template('workstation_settings/globalvar/create.html',
                           globalvar=globalvar,
                           form=form)


@blueprint.route("/workstation-settings/globalvar/<int:id>/edit", methods=['GET'])
def edit(id):
    globalvar = GlobalVar.query.get(id)
    form = GlobalVarForm(obj=globalvar)

    return render_template('workstation_settings/globalvar/edit.html',
                           globalvar=globalvar,
                           form=form)


@blueprint.route("/workstation-settings/globalvar", methods=['POST'])
def store():
    globalvar = GlobalVar()
    globalvar.workstation_id = kernel().workstation.id

    form = GlobalVarForm()

    if not form.validate():
        return render_template('workstation_settings/globalvar/create.html', globalvar=globalvar, form=form)

    form.populate_obj(globalvar)
    db_session.add(globalvar)
    db_session.commit()
    db_session.close()
    flash('globalvar was saved successfully', 'success')

    return redirect(url_for('workstation_settings.globalvar.index'))


@blueprint.route("/workstation-settings/globalvar/<int:id>", methods=['POST'])
def update(id):
    globalvar = GlobalVar().query.get(id)
    globalvar.workstation_id = kernel().workstation.id

    form = GlobalVarForm()

    if not form.validate():
        return render_template('workstation_settings/globalvar/create.html', globalvar=globalvar, form=form)

    form.populate_obj(globalvar)
    db_session.commit()
    db_session.close()
    flash('globalvar was saved successfully', 'success')

    return redirect(url_for('workstation_settings.globalvar.index'))



@blueprint.route("/workstation-settings/globalvar/<int:id>", methods=['DELETE'])
def delete(id):
    globalvar =GlobalVar.query.get(id)
    db_session.delete(globalvar)
    db_session.commit()

    flash('globalvar was deleted successfully', 'success')

    return redirect(url_for('workstation_settings.globalvar.index'))