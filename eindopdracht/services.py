"""Logicalaag: alle databasebewerkingen en bedrijfsregels.

De views (routes) roepen alleen deze functies aan en bevatten zelf geen queries.
Lijsten worden opgehaald uit de SQL-views (één query met joins i.p.v. een query per rij).
"""
import os

from sqlalchemy import func, or_

from eindopdracht import db
from eindopdracht.models import (Begeleider, BegeleiderStatistiek, Instelling, InstellingStatistiek,
                                 Interesse, Stage, StageOverzicht, Student, User)


# ==========================================================================
# Stages (publiek en student)
# ==========================================================================
def recente_stages(limiet=None):
    query = StageOverzicht.query.order_by(StageOverzicht.stage_id.desc())
    return query.limit(limiet).all() if limiet else query.all()


def open_aanbod():
    return (StageOverzicht.query.filter(StageOverzicht.beschikbaar.is_(True))
            .order_by(StageOverzicht.stage_id.desc()).all())


def zoek_stages(q='', soort='', status=''):
    query = StageOverzicht.query
    if q:
        patroon = f'%{q}%'
        query = query.filter(or_(StageOverzicht.instelling_naam.ilike(patroon),
                                 StageOverzicht.periode.ilike(patroon),
                                 StageOverzicht.begeleider_naam.ilike(patroon)))
    if soort in ('ICT', 'marketing'):
        query = query.filter(StageOverzicht.instelling_soort == soort)
    if status == 'beschikbaar':
        query = query.filter(StageOverzicht.beschikbaar.is_(True))
    elif status == 'bezet':
        query = query.filter(StageOverzicht.beschikbaar.is_(False))
    return query.order_by(StageOverzicht.stage_id.desc()).all()


def stage_overzicht_of_404(stage_id):
    return db.get_or_404(StageOverzicht, stage_id)


def stage_of_404(stage_id):
    return db.get_or_404(Stage, stage_id)


def stages_van_student(student_id):
    return (StageOverzicht.query.filter_by(student_id=student_id)
            .order_by(StageOverzicht.stage_id.desc()).all())


def interesses_van_student(student_id):
    return (Interesse.query.filter_by(student_id=student_id)
            .order_by(Interesse.aangemaakt_op.desc()).all())


def kerncijfers():
    """Totalen voor de homepage/dashboard, berekend in één aggregatiequery op de view."""
    totaal, open_, gemiddeld = db.session.query(
        func.count(StageOverzicht.stage_id),
        func.coalesce(func.sum(StageOverzicht.beschikbaar), 0),
        func.round(func.avg(StageOverzicht.cijfer), 1),
    ).one()
    return {
        'stages': totaal,
        'open': open_,
        'gemiddeld_cijfer': gemiddeld,
        'instellingen': db.session.query(func.count(Instelling.id)).scalar(),
        'studenten': db.session.query(func.count(Student.id)).scalar(),
        'begeleiders': db.session.query(func.count(Begeleider.id)).scalar(),
        'interesses': db.session.query(func.count(Interesse.id)).scalar(),
    }


def partner_instellingen(limiet=8):
    return (InstellingStatistiek.query
            .order_by(InstellingStatistiek.aantal_stages.desc(), InstellingStatistiek.naam)
            .limit(limiet).all())


def heeft_interesse_getoond(stage_id, email):
    return Interesse.query.filter_by(stage_id=stage_id, email=email).first() is not None


def registreer_interesse(stage, naam, email, motivatie, student=None):
    interesse = Interesse(stage=stage, naam=naam, email=email.lower(), motivatie=motivatie,
                          student=student)
    db.session.add(interesse)
    db.session.commit()
    return interesse


def trek_interesse_in(interesse):
    db.session.delete(interesse)
    db.session.commit()


# ==========================================================================
# Accounts
# ==========================================================================
def zoek_gebruiker_op_email(email):
    return User.query.filter(func.lower(User.email) == email.strip().lower()).first()


def registreer_gebruiker(voornaam, achternaam, email, username, password, rol):
    """Maakt een account. Een student krijgt ook een rij in de tabel studenten."""
    student = Student(voornaam=voornaam, achternaam=achternaam) if rol == 'student' else None
    user = User(email=email.strip().lower(), username=username.strip(), password=password,
                role=rol, student=student)
    db.session.add(user)
    db.session.commit()
    return user


def werk_profiel_bij(user, email, username, voornaam=None, achternaam=None, nieuw_wachtwoord=None):
    user.email = email.strip().lower()
    user.username = username.strip()
    if user.student and voornaam and achternaam:
        user.student.voornaam = voornaam
        user.student.achternaam = achternaam
    if nieuw_wachtwoord:
        user.set_password(nieuw_wachtwoord)
    db.session.commit()


def verwijder_account(user):
    """Verwijdert het account; bij een student ook de studentgegevens (stages komen weer vrij)."""
    if user.student:
        db.session.delete(user.student)  # account verdwijnt via ON DELETE CASCADE
    else:
        db.session.delete(user)
    db.session.commit()


# ==========================================================================
# Beheer: dashboard
# ==========================================================================
def dashboard_gegevens():
    return {
        'cijfers': kerncijfers(),
        'instellingen': InstellingStatistiek.query.order_by(InstellingStatistiek.aantal_stages.desc()).all(),
        'begeleiders': BegeleiderStatistiek.query.order_by(BegeleiderStatistiek.aantal_stages.desc()).all(),
        'per_soort': db.session.query(
            InstellingStatistiek.soort,
            func.sum(InstellingStatistiek.aantal_stages),
            func.sum(InstellingStatistiek.aantal_open),
        ).group_by(InstellingStatistiek.soort).all(),
        'nieuwste_interesses': Interesse.query.order_by(Interesse.aangemaakt_op.desc()).limit(5).all(),
    }


# ==========================================================================
# Beheer: stages
# ==========================================================================
def vul_stage_keuzes(form):
    form.instelling_id.choices = [(i.id, f'{i.naam} ({i.soort})')
                                  for i in Instelling.query.order_by(Instelling.naam)]
    form.student_id.choices = [(0, '— Openstaand (zichtbaar in aanbod) —')] + [
        (s.id, s.naam) for s in Student.query.order_by(Student.achternaam, Student.voornaam)]
    form.begeleider_id.choices = [(0, '— Nog geen begeleider —')] + [
        (b.id, b.naam) for b in Begeleider.query.order_by(Begeleider.achternaam, Begeleider.voornaam)]


def stage_opslaan(stage, instelling_id, student_id, begeleider_id, periode, cijfer):
    if stage is None:
        stage = Stage(periode=periode.strip())
    stage.instelling_id = instelling_id
    stage.student_id = student_id or None
    stage.begeleider_id = begeleider_id or None
    stage.periode = periode.strip()
    stage.cijfer = cijfer
    db.session.add(stage)
    db.session.commit()
    return stage


def student_heeft_al_stage_in_periode(student_id, periode, behalve_stage_id=None):
    if not student_id:
        return False
    query = Stage.query.filter(Stage.student_id == student_id,
                               func.lower(Stage.periode) == periode.strip().lower())
    if behalve_stage_id:
        query = query.filter(Stage.id != behalve_stage_id)
    return query.first() is not None


def stages_beheer(q=''):
    query = StageOverzicht.query
    if q:
        patroon = f'%{q}%'
        query = query.filter(or_(StageOverzicht.instelling_naam.ilike(patroon),
                                 StageOverzicht.student_naam.ilike(patroon),
                                 StageOverzicht.begeleider_naam.ilike(patroon),
                                 StageOverzicht.periode.ilike(patroon)))
    return query.order_by(StageOverzicht.stage_id.desc()).all()


def verwijder(obj):
    db.session.delete(obj)
    db.session.commit()


# ==========================================================================
# Beheer: instellingen
# ==========================================================================
def instellingen_overzicht():
    return InstellingStatistiek.query.order_by(InstellingStatistiek.naam).all()


def instelling_opslaan(instelling, naam, soort, afbeelding=None, verwijder_afbeelding=False):
    if instelling is None:
        instelling = Instelling(naam.strip(), soort)
    instelling.naam = naam.strip()
    instelling.soort = soort
    db.session.add(instelling)
    db.session.commit()  # commit eerst: het id is nodig voor de bestandsnaam

    if verwijder_afbeelding and os.path.isfile(instelling.afbeelding_pad):
        os.remove(instelling.afbeelding_pad)
    if afbeelding and afbeelding.filename:
        os.makedirs(os.path.dirname(instelling.afbeelding_pad), exist_ok=True)
        afbeelding.save(instelling.afbeelding_pad)
    return instelling


def verwijder_instelling(instelling):
    """Verwijdert een instelling + logo. Weigert als er nog stages aan hangen."""
    aantal = len(instelling.stages)
    if aantal:
        return False, (f"'{instelling.naam}' heeft nog {aantal} stage(s). "
                       f"Verwijder of verplaats die stages eerst.")
    pad = instelling.afbeelding_pad
    verwijder(instelling)
    if os.path.isfile(pad):
        os.remove(pad)
    return True, f"Instelling '{instelling.naam}' verwijderd."


# ==========================================================================
# Beheer: studenten, begeleiders en interesses
# ==========================================================================
def studenten_overzicht():
    rijen = (db.session.query(Student, func.count(Stage.id), User.email)
             .outerjoin(Stage, Stage.student_id == Student.id)
             .outerjoin(User, User.student_id == Student.id)
             .group_by(Student.id, User.email)
             .order_by(Student.achternaam, Student.voornaam).all())
    return [{'student': s, 'aantal_stages': n, 'email': e} for s, n, e in rijen]


def begeleiders_overzicht():
    return BegeleiderStatistiek.query.order_by(BegeleiderStatistiek.naam).all()


def persoon_opslaan(model, persoon, voornaam, achternaam):
    """Maakt of wijzigt een Student of Begeleider."""
    if persoon is None:
        persoon = model(voornaam.strip(), achternaam.strip())
    persoon.voornaam = voornaam.strip()
    persoon.achternaam = achternaam.strip()
    db.session.add(persoon)
    db.session.commit()
    return persoon


def interesses_overzicht():
    return (Interesse.query.join(Stage).join(Instelling)
            .order_by(Interesse.aangemaakt_op.desc()).all())


def wijs_interesse_toe(interesse):
    """Koppelt de student van een interesse aan de stage, als die nog vrij is."""
    stage = interesse.stage
    if not interesse.student_id:
        return False, 'Deze interesse is niet van een geregistreerde student.'
    if not stage.beschikbaar:
        return False, 'Deze stage is al aan een student toegewezen.'
    stage.student_id = interesse.student_id
    db.session.delete(interesse)
    db.session.commit()
    return True, f'Stage bij {stage.instelling.naam} toegewezen aan {stage.student.naam}.'
