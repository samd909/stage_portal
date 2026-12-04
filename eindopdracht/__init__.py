"""HBO Stageportaal: initialisatie van de Flask-app, extensies en blueprints."""
import os

from flask import Flask
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect
from sqlalchemy import event
from sqlalchemy.engine import Engine

app = Flask(__name__)

app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'mijngeheimesleutel')
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL', 'sqlite:///' + os.path.join(basedir, 'data.sqlite'))
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Code die nodig is om je te registreren als administratief medewerker
app.config['BEHEERCODE'] = os.environ.get('BEHEERCODE', 'stagebureau')
# Afbeeldingen van instellingen: static/img/instellingen/<instelling_id>.png
app.config['INSTELLING_IMG_DIR'] = os.path.join('img', 'instellingen')
app.config['DEFAULT_IMG'] = 'img/default.svg'
app.config['MAX_CONTENT_LENGTH'] = 4 * 1024 * 1024  # max. 4 MB uploads

db = SQLAlchemy(app)
migrate = Migrate(app, db)
csrf = CSRFProtect(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Log in om deze pagina te bekijken.'
login_manager.login_message_category = 'info'


@event.listens_for(Engine, 'connect')
def _sqlite_foreign_keys(dbapi_connection, connection_record):
    """Laat SQLite foreign keys (ON DELETE SET NULL / CASCADE) afdwingen."""
    cursor = dbapi_connection.cursor()
    cursor.execute('PRAGMA foreign_keys=ON')
    cursor.close()


from eindopdracht import models, commands  # noqa: E402,F401
from eindopdracht.main.views import main_blueprint  # noqa: E402
from eindopdracht.auth.views import auth_blueprint  # noqa: E402
from eindopdracht.stages.views import stages_blueprint  # noqa: E402
from eindopdracht.beheer.views import beheer_blueprint  # noqa: E402

app.register_blueprint(main_blueprint)
app.register_blueprint(auth_blueprint, url_prefix='/auth')
app.register_blueprint(stages_blueprint, url_prefix='/stages')
app.register_blueprint(beheer_blueprint, url_prefix='/beheer')
