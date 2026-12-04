from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, Optional


class InteresseForm(FlaskForm):
    naam = StringField('Je naam', validators=[DataRequired(), Length(max=120)])
    email = StringField('E-mailadres', validators=[DataRequired(), Email(), Length(max=120)])
    motivatie = TextAreaField('Korte motivatie (optioneel)', validators=[Optional(), Length(max=500)])
    submit = SubmitField('Interesse versturen')
