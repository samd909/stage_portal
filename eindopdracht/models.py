"""Databaselaag: tabellen (casus: studenten, instellingen, begeleiders, stages)
plus gebruikersaccounts, interesses en read-only SQL-views."""
import os
from datetime import datetime

from flask import current_app, url_for
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from eindopdracht import db, login_manager

SOORTEN = [('ICT', 'ICT'), ('marketing', 'Marketing')]
ROLLEN = [('student', 'Student'), ('admin', 'Administratief medewerker')]


# --------------------------------------------------------------------------
# Afbeeldingen van instellingen (bestand: static/img/instellingen/<id>.png)
# --------------------------------------------------------------------------
def instelling_afbeelding_pad(instelling_id):
    return os.path.join(current_app.static_folder,
                        current_app.config['INSTELLING_IMG_DIR'], f'{instelling_id}.png')


def instelling_afbeelding_url(instelling_id):
    """URL van het logo van een instelling, of de standaardafbeelding."""
    pad = instelling_afbeelding_pad(instelling_id)
    if os.path.isfile(pad):
        relatief = f"{current_app.config['INSTELLING_IMG_DIR']}/{instelling_id}.png".replace(os.sep, '/')
        # ?v=... zorgt dat de browser een vervangen logo opnieuw ophaalt
        return url_for('static', filename=relatief, v=int(os.path.getmtime(pad)))
    return url_for('static', filename=current_app.config['DEFAULT_IMG'])


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# --------------------------------------------------------------------------
# Tabellen uit de casus
# --------------------------------------------------------------------------
class Student(db.Model):
    __tablename__ = 'studenten'

    id = db.Column(db.Integer, primary_key=True)
    voornaam = db.Column(db.String(80), nullable=False)
    achternaam = db.Column(db.String(80), nullable=False)

    stages = db.relationship('Stage', back_populates='student', passive_deletes=True)
    account = db.relationship('User', back_populates='student', uselist=False, passive_deletes=True)

    def __init__(self, voornaam, achternaam):
        self.voornaam = voornaam
        self.achternaam = achternaam

    def __repr__(self):
        return f'Student {self.voornaam} {self.achternaam}'

    @property
    def naam(self):
        return f'{self.voornaam} {self.achternaam}'


class Begeleider(db.Model):
    __tablename__ = 'begeleiders'

    id = db.Column(db.Integer, primary_key=True)
    voornaam = db.Column(db.String(80), nullable=False)
    achternaam = db.Column(db.String(80), nullable=False)

    stages = db.relationship('Stage', back_populates='begeleider', passive_deletes=True)

    def __init__(self, voornaam, achternaam):
        self.voornaam = voornaam
        self.achternaam = achternaam

    def __repr__(self):
        return f'Begeleider {self.voornaam} {self.achternaam}'

    @property
    def naam(self):
        return f'{self.voornaam} {self.achternaam}'


class Instelling(db.Model):
    __tablename__ = 'instellingen'

    id = db.Column(db.Integer, primary_key=True)
    naam = db.Column(db.String(120), nullable=False)
    soort = db.Column(db.String(30), nullable=False)  # 'ICT' of 'marketing'

    stages = db.relationship('Stage', back_populates='instelling')

    def __init__(self, naam, soort):
        self.naam = naam
        self.soort = soort

    def __repr__(self):
        return f'Instelling {self.naam} ({self.soort})'

    @property
    def afbeelding_pad(self):
        return instelling_afbeelding_pad(self.id)

    @property
    def afbeelding_url(self):
        return instelling_afbeelding_url(self.id)


class Stage(db.Model):
    __tablename__ = 'stages'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('studenten.id', ondelete='SET NULL'), nullable=True)
    instelling_id = db.Column(db.Integer, db.ForeignKey('instellingen.id'), nullable=False)
    begeleider_id = db.Column(db.Integer, db.ForeignKey('begeleiders.id', ondelete='SET NULL'), nullable=True)
    cijfer = db.Column(db.Float, nullable=True)
    periode = db.Column(db.String(50), nullable=False)

    student = db.relationship('Student', back_populates='stages')
    instelling = db.relationship('Instelling', back_populates='stages')
    begeleider = db.relationship('Begeleider', back_populates='stages')
    interesses = db.relationship('Interesse', back_populates='stage', passive_deletes=True)

    def __init__(self, periode, instelling=None, student=None, begeleider=None, cijfer=None,
                 instelling_id=None, student_id=None, begeleider_id=None):
        self.periode = periode
        self.cijfer = cijfer
        # Koppelen kan met een object (seed) of met een id (formulier)
        if instelling is not None:
            self.instelling = instelling
        else:
            self.instelling_id = instelling_id
        if student is not None:
            self.student = student
        else:
            self.student_id = student_id
        if begeleider is not None:
            self.begeleider = begeleider
        else:
            self.begeleider_id = begeleider_id

    def __repr__(self):
        return f'Stage {self.id} bij instelling {self.instelling_id}, {self.periode}'

    @property
    def beschikbaar(self):
        return self.student_id is None


# --------------------------------------------------------------------------
# Extra tabellen: inloggen en interesse tonen
# --------------------------------------------------------------------------
class User(db.Model, UserMixin):
    """Account om in te loggen. Een student-account is gekoppeld aan een rij in `studenten`."""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, index=True, nullable=False)
    username = db.Column(db.String(64), unique=True, index=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='student')
    student_id = db.Column(db.Integer, db.ForeignKey('studenten.id', ondelete='CASCADE'),
                           unique=True, nullable=True)

    student = db.relationship('Student', back_populates='account')

    def __init__(self, email, username, password, role='student', student=None):
        self.email = email
        self.username = username
        self.set_password(password)
        self.role = role
        self.student = student

    def __repr__(self):
        return f'User {self.username} ({self.role})'

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self):
        return self.role == 'admin'

    @property
    def is_student(self):
        return self.role == 'student' and self.student_id is not None

    @property
    def weergavenaam(self):
        return self.student.voornaam if self.student else self.username

    @property
    def rol_label(self):
        return dict(ROLLEN).get(self.role, self.role)


class Interesse(db.Model):
    """Interesse voor een stage, ook door niet-ingelogde bezoekers."""
    __tablename__ = 'interesses'

    id = db.Column(db.Integer, primary_key=True)
    stage_id = db.Column(db.Integer, db.ForeignKey('stages.id', ondelete='CASCADE'), nullable=False, index=True)
    student_id = db.Column(db.Integer, db.ForeignKey('studenten.id', ondelete='SET NULL'), nullable=True)
    naam = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    motivatie = db.Column(db.Text, nullable=True)
    aangemaakt_op = db.Column(db.DateTime, nullable=False, default=datetime.now)

    stage = db.relationship('Stage', back_populates='interesses')
    student = db.relationship('Student')

    def __init__(self, stage, naam, email, motivatie=None, student=None):
        self.stage = stage
        self.naam = naam
        self.email = email
        self.motivatie = motivatie
        self.student = student

    def __repr__(self):
        return f'Interesse van {self.naam} voor stage {self.stage_id}'


# --------------------------------------------------------------------------
# Read-only SQL-views (aangemaakt in de migratie). De database doet de joins
# en aggregaties, zodat de app per pagina maar één query nodig heeft.
# --------------------------------------------------------------------------
VIEW = {'info': {'is_view': True}}


class StageOverzicht(db.Model):
    """View `v_stage_overzicht`: stage + instelling + student + begeleider (joins)."""
    __tablename__ = 'v_stage_overzicht'
    __table_args__ = VIEW

    stage_id = db.Column(db.Integer, primary_key=True)
    periode = db.Column(db.String)
    cijfer = db.Column(db.Float)
    instelling_id = db.Column(db.Integer)
    instelling_naam = db.Column(db.String)
    instelling_soort = db.Column(db.String)
    student_id = db.Column(db.Integer)
    student_naam = db.Column(db.String)
    begeleider_id = db.Column(db.Integer)
    begeleider_naam = db.Column(db.String)
    beschikbaar = db.Column(db.Boolean)
    aantal_interesses = db.Column(db.Integer)

    @property
    def afbeelding_url(self):
        return instelling_afbeelding_url(self.instelling_id)


class InstellingStatistiek(db.Model):
    """View `v_instelling_statistiek`: aantallen en gemiddeld cijfer per instelling."""
    __tablename__ = 'v_instelling_statistiek'
    __table_args__ = VIEW

    instelling_id = db.Column(db.Integer, primary_key=True)
    naam = db.Column(db.String)
    soort = db.Column(db.String)
    aantal_stages = db.Column(db.Integer)
    aantal_open = db.Column(db.Integer)
    gemiddeld_cijfer = db.Column(db.Float)

    @property
    def afbeelding_url(self):
        return instelling_afbeelding_url(self.instelling_id)


class BegeleiderStatistiek(db.Model):
    """View `v_begeleider_statistiek`: aantal studenten en gemiddeld cijfer per begeleider."""
    __tablename__ = 'v_begeleider_statistiek'
    __table_args__ = VIEW

    begeleider_id = db.Column(db.Integer, primary_key=True)
    naam = db.Column(db.String)
    aantal_stages = db.Column(db.Integer)
    gemiddeld_cijfer = db.Column(db.Float)
