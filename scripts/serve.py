"""Production WSGI entry point. Initializes catalogs, never development accounts."""
import os
from waitress import serve
from app import create_app
from scripts.init_db import initialize

app=create_app()
with app.app_context(): initialize()

if __name__=='__main__': serve(app,host='0.0.0.0',port=int(os.getenv('PORT','5000')),threads=4)
