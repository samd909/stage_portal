from flask import Blueprint, flash, redirect, render_template, url_for

from eindopdracht import services
from eindopdracht.main.forms import ContactForm

main_blueprint = Blueprint('main', __name__, template_folder='templates')


def _render_home(form):
    return render_template('main/home.html',
                           stages=services.recente_stages(limiet=9),
                           cijfers=services.kerncijfers(),
                           partners=services.partner_instellingen(),
                           form=form)


@main_blueprint.get('/')
def home():
    return _render_home(ContactForm())


@main_blueprint.get('/contact')
def contact():
    return render_template('main/contact.html', form=ContactForm())


@main_blueprint.get('/privacy')
def privacy():
    return render_template('main/privacy.html')


@main_blueprint.get('/algemene-voorwaarden')
def voorwaarden():
    return render_template('main/voorwaarden.html')


@main_blueprint.post('/contact')
def contact_versturen():
    form = ContactForm()
    if form.validate_on_submit():
        flash(f"Bedankt {form.naam.data}, je bericht over '{form.onderwerp.data}' is ontvangen.", 'success')
        return redirect(url_for('main.contact'))
    flash('Controleer de velden van het contactformulier.', 'error')
    return render_template('main/contact.html', form=form), 400


@main_blueprint.app_errorhandler(403)
def geen_toegang(error):
    return render_template('errors/403.html'), 403


@main_blueprint.app_errorhandler(404)
def niet_gevonden(error):
    return render_template('errors/404.html'), 404


@main_blueprint.app_errorhandler(413)
def te_groot(error):
    flash('Het bestand is te groot (maximaal 4 MB).', 'error')
    return render_template('errors/404.html', titel='Bestand te groot'), 413


@main_blueprint.app_errorhandler(500)
def serverfout(error):
    return render_template('errors/500.html'), 500
