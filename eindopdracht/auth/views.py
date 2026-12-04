from urllib.parse import urlsplit

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required, login_user, logout_user

from eindopdracht import services
from eindopdracht.auth.forms import AccountVerwijderenForm, LoginForm, ProfielForm, RegistrationForm

auth_blueprint = Blueprint('auth', __name__, template_folder='templates')


def _startpagina(user):
    return url_for('beheer.dashboard') if user.is_admin else url_for('stages.mijn_stages')


def _veilige_next(next_url):
    """Alleen interne redirects toestaan (voorkomt open redirects)."""
    if next_url and urlsplit(next_url).netloc == '' and next_url.startswith('/'):
        return next_url
    return None


@auth_blueprint.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(_startpagina(current_user))
    form = LoginForm()
    if form.validate_on_submit():
        user = services.zoek_gebruiker_op_email(form.email.data)
        if user is not None and user.check_password(form.password.data):
            login_user(user, remember=form.onthoud.data)
            session['laatste_email'] = user.email
            flash(f'Welkom terug, {user.weergavenaam}!', 'success')
            return redirect(_veilige_next(request.args.get('next')) or _startpagina(user))
        flash('Ongeldig e-mailadres of wachtwoord.', 'error')
    elif request.method == 'GET':
        form.email.data = session.get('laatste_email', '')
    return render_template('auth/login.html', form=form)


@auth_blueprint.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(_startpagina(current_user))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = services.registreer_gebruiker(
            voornaam=form.voornaam.data, achternaam=form.achternaam.data, email=form.email.data,
            username=form.username.data, password=form.password.data, rol=form.role.data)
        login_user(user)
        flash(f'Welkom {user.weergavenaam}, je account is aangemaakt en je bent ingelogd.', 'success')
        return redirect(_startpagina(user))
    return render_template('auth/register.html', form=form)


@auth_blueprint.post('/logout')
@login_required
def logout():
    logout_user()
    flash('Je bent nu uitgelogd.', 'info')
    return redirect(url_for('main.home'))


@auth_blueprint.route('/profiel', methods=['GET', 'POST'])
@login_required
def profiel():
    form = ProfielForm(obj=current_user)
    if request.method == 'GET' and current_user.student:
        form.voornaam.data = current_user.student.voornaam
        form.achternaam.data = current_user.student.achternaam
    if form.validate_on_submit():
        services.werk_profiel_bij(current_user, email=form.email.data, username=form.username.data,
                                  voornaam=form.voornaam.data, achternaam=form.achternaam.data,
                                  nieuw_wachtwoord=form.nieuw_wachtwoord.data)
        flash('Je profiel is bijgewerkt.', 'success')
        return redirect(url_for('auth.profiel'))
    return render_template('auth/profiel.html', form=form, verwijder_form=AccountVerwijderenForm())


@auth_blueprint.post('/profiel/verwijderen')
@login_required
def account_verwijderen():
    form = AccountVerwijderenForm()
    if form.validate_on_submit() and current_user.check_password(form.wachtwoord.data):
        user = current_user._get_current_object()
        logout_user()
        services.verwijder_account(user)
        flash('Je account is verwijderd.', 'info')
        return redirect(url_for('main.home'))
    flash('Wachtwoord klopt niet; account niet verwijderd.', 'error')
    return redirect(url_for('auth.profiel'))
