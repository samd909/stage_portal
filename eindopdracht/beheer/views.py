"""Beheer voor administratief medewerkers: CRUD op stages, instellingen,
studenten, begeleiders en interesses. Alle routes vereisen de rol admin."""
from flask import Blueprint, flash, redirect, render_template, request, url_for

from eindopdracht import db, services
from eindopdracht.beheer.forms import InstellingForm, PersoonForm, StageForm
from eindopdracht.decorators import admin_required
from eindopdracht.models import Begeleider, Instelling, Interesse, Stage, Student

beheer_blueprint = Blueprint('beheer', __name__, template_folder='templates')


@beheer_blueprint.before_request
@admin_required
def _alleen_admin():
    """Elke route in deze blueprint is alleen voor admins."""


@beheer_blueprint.get('/')
def dashboard():
    return render_template('beheer/dashboard.html', **services.dashboard_gegevens())


# ---------------------------------------------------------------- stages
@beheer_blueprint.get('/stages')
def stages():
    q = request.args.get('q', '').strip()
    return render_template('beheer/stages.html', stages=services.stages_beheer(q), q=q)


def _stage_formulier(stage=None):
    form = StageForm(obj=stage)
    services.vul_stage_keuzes(form)
    if request.method == 'GET':
        if stage:
            form.student_id.data = stage.student_id or 0
            form.begeleider_id.data = stage.begeleider_id or 0
        else:
            form.instelling_id.data = request.args.get('instelling_id', type=int)
    if form.validate_on_submit():
        if services.student_heeft_al_stage_in_periode(form.student_id.data, form.periode.data,
                                                      stage.id if stage else None):
            form.student_id.errors.append('Deze student heeft in deze periode al een stage.')
        else:
            nieuw = stage is None
            stage = services.stage_opslaan(stage, form.instelling_id.data, form.student_id.data,
                                           form.begeleider_id.data, form.periode.data, form.cijfer.data)
            flash(f"Stage bij {stage.instelling.naam} {'toegevoegd' if nieuw else 'aangepast'}.", 'success')
            return redirect(url_for('beheer.stages'))
    return render_template('beheer/stage_form.html', form=form, stage=stage)


@beheer_blueprint.route('/stages/nieuw', methods=['GET', 'POST'])
def stage_nieuw():
    if not Instelling.query.first():
        flash('Voeg eerst een instelling toe voordat je een stage aanmaakt.', 'info')
        return redirect(url_for('beheer.instelling_nieuw'))
    return _stage_formulier()


@beheer_blueprint.route('/stages/<int:stage_id>/bewerken', methods=['GET', 'POST'])
def stage_bewerken(stage_id):
    return _stage_formulier(db.get_or_404(Stage, stage_id))


@beheer_blueprint.post('/stages/<int:stage_id>/verwijderen')
def stage_verwijderen(stage_id):
    stage = db.get_or_404(Stage, stage_id)
    naam = stage.instelling.naam
    services.verwijder(stage)
    flash(f'Stage bij {naam} verwijderd.', 'success')
    return redirect(url_for('beheer.stages'))


# ---------------------------------------------------------------- instellingen
@beheer_blueprint.get('/instellingen')
def instellingen():
    return render_template('beheer/instellingen.html', instellingen=services.instellingen_overzicht())


def _instelling_formulier(instelling=None):
    form = InstellingForm(obj=instelling)
    if form.validate_on_submit():
        nieuw = instelling is None
        instelling = services.instelling_opslaan(instelling, form.naam.data, form.soort.data,
                                                 form.afbeelding.data, form.verwijder_afbeelding.data)
        flash(f"Instelling '{instelling.naam}' {'toegevoegd' if nieuw else 'aangepast'}.", 'success')
        return redirect(url_for('beheer.instellingen'))
    return render_template('beheer/instelling_form.html', form=form, instelling=instelling)


@beheer_blueprint.route('/instellingen/nieuw', methods=['GET', 'POST'])
def instelling_nieuw():
    return _instelling_formulier()


@beheer_blueprint.route('/instellingen/<int:instelling_id>/bewerken', methods=['GET', 'POST'])
def instelling_bewerken(instelling_id):
    return _instelling_formulier(db.get_or_404(Instelling, instelling_id))


@beheer_blueprint.post('/instellingen/<int:instelling_id>/verwijderen')
def instelling_verwijderen(instelling_id):
    gelukt, melding = services.verwijder_instelling(db.get_or_404(Instelling, instelling_id))
    flash(melding, 'success' if gelukt else 'error')
    return redirect(url_for('beheer.instellingen'))


# ---------------------------------------------------------------- studenten & begeleiders
def _persoon_formulier(model, persoon, soort, lijst_endpoint):
    form = PersoonForm(obj=persoon)
    if form.validate_on_submit():
        nieuw = persoon is None
        persoon = services.persoon_opslaan(persoon or model(), form.voornaam.data, form.achternaam.data)
        flash(f"{soort.capitalize()} {persoon.naam} {'toegevoegd' if nieuw else 'aangepast'}.", 'success')
        return redirect(url_for(lijst_endpoint))
    return render_template('beheer/persoon_form.html', form=form, persoon=persoon, soort=soort,
                           terug=url_for(lijst_endpoint))


@beheer_blueprint.get('/studenten')
def studenten():
    return render_template('beheer/studenten.html', studenten=services.studenten_overzicht())


@beheer_blueprint.route('/studenten/nieuw', methods=['GET', 'POST'])
def student_nieuw():
    return _persoon_formulier(Student, None, 'student', 'beheer.studenten')


@beheer_blueprint.route('/studenten/<int:student_id>/bewerken', methods=['GET', 'POST'])
def student_bewerken(student_id):
    return _persoon_formulier(Student, db.get_or_404(Student, student_id), 'student', 'beheer.studenten')


@beheer_blueprint.post('/studenten/<int:student_id>/verwijderen')
def student_verwijderen(student_id):
    student = db.get_or_404(Student, student_id)
    naam = student.naam
    services.verwijder(student)  # stages komen vrij (SET NULL), account verdwijnt (CASCADE)
    flash(f'Student {naam} verwijderd; gekoppelde stages staan weer open.', 'success')
    return redirect(url_for('beheer.studenten'))


@beheer_blueprint.get('/begeleiders')
def begeleiders():
    return render_template('beheer/begeleiders.html', begeleiders=services.begeleiders_overzicht())


@beheer_blueprint.route('/begeleiders/nieuw', methods=['GET', 'POST'])
def begeleider_nieuw():
    return _persoon_formulier(Begeleider, None, 'begeleider', 'beheer.begeleiders')


@beheer_blueprint.route('/begeleiders/<int:begeleider_id>/bewerken', methods=['GET', 'POST'])
def begeleider_bewerken(begeleider_id):
    return _persoon_formulier(Begeleider, db.get_or_404(Begeleider, begeleider_id),
                              'begeleider', 'beheer.begeleiders')


@beheer_blueprint.post('/begeleiders/<int:begeleider_id>/verwijderen')
def begeleider_verwijderen(begeleider_id):
    begeleider = db.get_or_404(Begeleider, begeleider_id)
    naam = begeleider.naam
    services.verwijder(begeleider)  # stages houden geen begeleider meer (SET NULL)
    flash(f'Begeleider {naam} verwijderd.', 'success')
    return redirect(url_for('beheer.begeleiders'))


# ---------------------------------------------------------------- interesses
@beheer_blueprint.get('/interesses')
def interesses():
    return render_template('beheer/interesses.html', interesses=services.interesses_overzicht())


@beheer_blueprint.post('/interesses/<int:interesse_id>/toewijzen')
def interesse_toewijzen(interesse_id):
    gelukt, melding = services.wijs_interesse_toe(db.get_or_404(Interesse, interesse_id))
    flash(melding, 'success' if gelukt else 'error')
    return redirect(url_for('beheer.interesses'))


@beheer_blueprint.post('/interesses/<int:interesse_id>/verwijderen')
def interesse_verwijderen(interesse_id):
    services.verwijder(db.get_or_404(Interesse, interesse_id))
    flash('Interesse verwijderd.', 'success')
    return redirect(url_for('beheer.interesses'))
