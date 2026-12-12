from functools import wraps
from flask import abort, request
from flask_login import current_user, login_required
from .models import db, StudentProfile, ActivityLog
import math

def roles(*allowed):
    def decorate(fn):
        @wraps(fn)
        @login_required
        def wrapped(*args, **kwargs):
            if current_user.role not in allowed: abort(403)
            return fn(*args, **kwargs)
        return wrapped
    return decorate

def payload():
    value = request.get_json(silent=True) if request.is_json else request.form
    if not hasattr(value, 'get'): raise ValueError('Provide a JSON object or form fields.')
    return value

def text(data, key, maximum=1000, required=False):
    value = str(data.get(key, '')).strip()
    if len(value) > maximum or (required and not value): raise ValueError(f'{key}: enter 1 to {maximum} characters.')
    return value

def number(data, key, low=0, high=100):
    try: value = float(data[key])
    except (KeyError, TypeError, ValueError): raise ValueError(f'{key}: enter a number.')
    if not math.isfinite(value) or not low <= value <= high: raise ValueError(f'{key}: must be between {low} and {high}.')
    return value

def student_access(sid):
    student = db.get_or_404(StudentProfile, sid)
    if current_user.role == 'admin' or student.user_id == current_user.id or (current_user.role == 'teacher' and student.teacher_id == current_user.id): return student
    abort(403)

def audit(action):
    db.session.add(ActivityLog(user_id=current_user.id, data={'action': action}))

def errors(blueprint):
    @blueprint.errorhandler(ValueError)
    def invalid(error):
        db.session.rollback()
        return {'error': str(error)}, 400
