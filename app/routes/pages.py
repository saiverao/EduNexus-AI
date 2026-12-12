from flask import Blueprint, render_template, abort
from flask_login import login_required, current_user

pages = Blueprint('pages', __name__)
MODULES = {'dashboard':'Your next chapter starts here', 'admissions':'Find your academic direction', 'students':'Student workspace', 'performance':'Understand your academic trajectory', 'resume':'Make your experience stand out', 'careers':'Find work that fits you', 'learning':'Turn ambition into a plan', 'interviews':'Build confidence, one answer at a time', 'analytics':'Your progress, in perspective', 'admin':'Manage your institution', 'profile':'Your story, your direction'}

@pages.get('/')
def landing(): return render_template('landing.html')

@pages.get('/<module>')
@login_required
def workspace(module):
    if module not in MODULES: abort(404)
    if module == 'admin' and current_user.role != 'admin': abort(403)
    return render_template('workspace.html', module=module, title=MODULES[module])
