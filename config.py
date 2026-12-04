import os

BASEDIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'mijngeheimesleutel')
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'sqlite:///' + os.path.join(BASEDIR, 'eindopdracht', 'data.sqlite')
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Code die nodig is om je te registreren als administratief medewerker.
    BEHEERCODE = os.environ.get('BEHEERCODE', 'stagebureau')

    # Afbeeldingen van instellingen: static/img/instellingen/<instelling_id>.png
    INSTELLING_IMG_DIR = os.path.join('img', 'instellingen')
    DEFAULT_IMG = 'img/default.svg'
    MAX_CONTENT_LENGTH = 4 * 1024 * 1024  # max. 4 MB uploads
