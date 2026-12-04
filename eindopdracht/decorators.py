from functools import wraps

from flask import abort
from flask_login import current_user, login_required


def admin_required(f):
    """Route alleen toegankelijk voor ingelogde administratief medewerkers (anders 403)."""
    @wraps(f)
    @login_required
    def wrapper(*args, **kwargs):
        if not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return wrapper


def student_required(f):
    """Route alleen toegankelijk voor ingelogde studenten (anders 403)."""
    @wraps(f)
    @login_required
    def wrapper(*args, **kwargs):
        if not current_user.is_student:
            abort(403)
        return f(*args, **kwargs)
    return wrapper
