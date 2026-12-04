from flask import current_app
from flask_login import current_user
from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, SelectField, StringField, SubmitField, ValidationError
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional

from eindopdracht.models import ROLLEN, User


def _email_bestaat(email, behalve=None):
    user = User.query.filter(User.email == email.strip().lower()).first()
    return user is not None and user != behalve


def _username_bestaat(username, behalve=None):
    user = User.query.filter_by(username=username.strip()).first()
    return user is not None and user != behalve


class RegistrationForm(FlaskForm):
    voornaam = StringField('Voornaam', validators=[DataRequired(), Length(max=80)])
    achternaam = StringField('Achternaam', validators=[DataRequired(), Length(max=80)])
    email = StringField('E-mailadres', validators=[DataRequired(), Email(), Length(max=120)])
    username = StringField('Gebruikersnaam', validators=[DataRequired(), Length(min=3, max=64)])
    role = SelectField('Ik ben een', choices=ROLLEN, default='student', validators=[DataRequired()])
    beheercode = PasswordField('Beheercode (alleen voor administratief medewerkers)', validators=[Optional()])
    password = PasswordField('Wachtwoord', validators=[
        DataRequired(), Length(min=6, message='Gebruik minimaal 6 tekens.'),
        EqualTo('pass_confirm', message='Wachtwoorden moeten overeenkomen!')])
    pass_confirm = PasswordField('Bevestig wachtwoord', validators=[DataRequired()])
    submit = SubmitField('Account aanmaken')

    def validate_email(self, field):
        if _email_bestaat(field.data):
            raise ValidationError('Dit e-mailadres staat al geregistreerd!')

    def validate_username(self, field):
        if _username_bestaat(field.data):
            raise ValidationError('Deze gebruikersnaam is al vergeven!')

    def validate_beheercode(self, field):
        if self.role.data == 'admin' and field.data != current_app.config['BEHEERCODE']:
            raise ValidationError('Onjuiste beheercode. Vraag deze op bij het stagebureau.')


class LoginForm(FlaskForm):
    email = StringField('E-mailadres', validators=[DataRequired(), Email()])
    password = PasswordField('Wachtwoord', validators=[DataRequired()])
    onthoud = BooleanField('Ingelogd blijven')
    submit = SubmitField('Inloggen')


class ProfielForm(FlaskForm):
    voornaam = StringField('Voornaam', validators=[Optional(), Length(max=80)])
    achternaam = StringField('Achternaam', validators=[Optional(), Length(max=80)])
    email = StringField('E-mailadres', validators=[DataRequired(), Email(), Length(max=120)])
    username = StringField('Gebruikersnaam', validators=[DataRequired(), Length(min=3, max=64)])
    nieuw_wachtwoord = PasswordField('Nieuw wachtwoord (leeg laten = niet wijzigen)', validators=[
        Optional(), Length(min=6, message='Gebruik minimaal 6 tekens.'),
        EqualTo('bevestig_wachtwoord', message='Wachtwoorden moeten overeenkomen!')])
    bevestig_wachtwoord = PasswordField('Bevestig nieuw wachtwoord', validators=[Optional()])
    huidig_wachtwoord = PasswordField('Huidig wachtwoord (ter bevestiging)', validators=[DataRequired()])
    submit = SubmitField('Wijzigingen opslaan')

    def validate_email(self, field):
        if _email_bestaat(field.data, behalve=current_user):
            raise ValidationError('Dit e-mailadres is al in gebruik.')

    def validate_username(self, field):
        if _username_bestaat(field.data, behalve=current_user):
            raise ValidationError('Deze gebruikersnaam is al vergeven!')

    def validate_huidig_wachtwoord(self, field):
        if not current_user.check_password(field.data):
            raise ValidationError('Huidig wachtwoord klopt niet.')


class AccountVerwijderenForm(FlaskForm):
    wachtwoord = PasswordField('Wachtwoord', validators=[DataRequired()])
    submit = SubmitField('Account definitief verwijderen')
