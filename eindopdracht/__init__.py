"""HBO Stageportaal: initialisatie van de Flask-app, extensies en blueprints."""
from flask import Flask
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect
from sqlalchemy import event
from sqlalchemy.engine import Engine

from config import Config

app = Flask(__name__)
app.config.from_object(Config)

db = SQLAlchemy(app)
migrate = Migrate(app, db)
csrf = CSRFProtect(app)

login_manager = LoginManager(app)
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
