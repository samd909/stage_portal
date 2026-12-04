from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import BooleanField, FloatField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange, Optional

from eindopdracht.models import SOORTEN


class StageForm(FlaskForm):
    instelling_id = SelectField('Instelling', coerce=int, validators=[DataRequired()])
    student_id = SelectField('Student', coerce=int, validators=[Optional()])
    begeleider_id = SelectField('Begeleider', coerce=int, validators=[Optional()])
    periode = StringField('Periode', validators=[DataRequired(), Length(max=50)],
                          render_kw={'placeholder': 'bijv. semester 1 2026'})
    cijfer = FloatField('Cijfer (1 – 10)', validators=[
        Optional(), NumberRange(min=1, max=10, message='Een cijfer ligt tussen 1 en 10.')])
    submit = SubmitField('Opslaan')


class InstellingForm(FlaskForm):
    naam = StringField('Naam van de instelling', validators=[DataRequired(), Length(max=120)])
    soort = SelectField('Soort instelling', choices=SOORTEN, validators=[DataRequired()])
    afbeelding = FileField('Logo (.png)', validators=[
        Optional(), FileAllowed(['png'], 'Alleen .png-bestanden zijn toegestaan!')])
    verwijder_afbeelding = BooleanField('Huidig logo verwijderen')
    submit = SubmitField('Opslaan')


class PersoonForm(FlaskForm):
    """Voor studenten en begeleiders (casus: id, voornaam, achternaam)."""
    voornaam = StringField('Voornaam', validators=[DataRequired(), Length(max=80)])
    achternaam = StringField('Achternaam', validators=[DataRequired(), Length(max=80)])
    submit = SubmitField('Opslaan')
