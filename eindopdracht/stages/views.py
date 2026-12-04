from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from flask_login import current_user

from eindopdracht import db, services
from eindopdracht.decorators import student_required
from eindopdracht.models import Interesse
from eindopdracht.stages.forms import InteresseForm

stages_blueprint = Blueprint('stages', __name__, template_folder='templates')


@stages_blueprint.get('/')
def aanbod():
    return render_template('stages/aanbod.html', aanbod=services.open_aanbod())


@stages_blueprint.get('/zoeken')
def zoeken():
    q = request.args.get('q', '').strip()
    soort = request.args.get('soort', '').strip()
    status = request.args.get('status', '').strip()
    return render_template('stages/zoeken.html', resultaten=services.zoek_stages(q, soort, status),
                           q=q, soort=soort, status=status)


def _interesse_form():
    """Vult het formulier vooraf in met de student of met de gegevens uit de sessie."""
    form = InteresseForm()
    if request.method == 'GET':
        if current_user.is_authenticated and current_user.student:
            form.naam.data = current_user.student.naam
            form.email.data = current_user.email
        else:
            form.naam.data = session.get('interesse_naam', '')
            form.email.data = session.get('interesse_email', '')
    return form


def _render_detail(stage_id, form, status=200):
    stage = services.stage_overzicht_of_404(stage_id)
    return render_template('stages/detail.html', stage=stage, form=form), status


@stages_blueprint.get('/<int:stage_id>')
def detail(stage_id):
    return _render_detail(stage_id, _interesse_form())


@stages_blueprint.post('/<int:stage_id>/interesse')
def interesse(stage_id):
    stage = services.stage_of_404(stage_id)
    if not stage.beschikbaar:
        flash('Deze stage is al toegewezen; interesse tonen is niet meer mogelijk.', 'error')
        return redirect(url_for('stages.detail', stage_id=stage_id))

    form = InteresseForm()
    if not form.validate_on_submit():
        return _render_detail(stage_id, form, 400)

    if services.heeft_interesse_getoond(stage_id, form.email.data.lower()):
        flash('Je hebt al interesse getoond voor deze stage.', 'info')
    else:
        student = current_user.student if current_user.is_authenticated else None
        services.registreer_interesse(stage, form.naam.data, form.email.data, form.motivatie.data, student)
        session['interesse_naam'] = form.naam.data  # onthouden voor de volgende keer
        session['interesse_email'] = form.email.data
        flash(f'Bedankt! Het stagebureau heeft je interesse voor {stage.instelling.naam} ontvangen.', 'success')
    return redirect(url_for('stages.detail', stage_id=stage_id))


@stages_blueprint.get('/mijn')
@student_required
def mijn_stages():
    student_id = current_user.student_id
    return render_template('stages/mijn_stages.html',
                           stages=services.stages_van_student(student_id),
                           interesses=services.interesses_van_student(student_id))


@stages_blueprint.post('/interesse/<int:interesse_id>/intrekken')
@student_required
def interesse_intrekken(interesse_id):
    interesse = db.get_or_404(Interesse, interesse_id)
    if interesse.student_id != current_user.student_id:
        abort(403)
    services.trek_interesse_in(interesse)
    flash('Je interesse is ingetrokken.', 'info')
    return redirect(url_for('stages.mijn_stages'))
