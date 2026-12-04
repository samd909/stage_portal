from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, Length


class ContactForm(FlaskForm):
    naam = StringField('Naam', validators=[DataRequired(), Length(max=120)])
    email = StringField('E-mailadres', validators=[DataRequired(), Email()])
    onderwerp = StringField('Onderwerp', validators=[DataRequired(), Length(max=120)])
    bericht = TextAreaField('Bericht', validators=[DataRequired(), Length(max=2000)])
    submit = SubmitField('Verstuur bericht')
