# from app import create_app, db

# # Simple migration script: create all tables defined by SQLAlchemy models
# app = create_app()

# with app.app_context():
#     db.create_all()
#     print("Database tables created.")

import os
import sys

# Add the project root to PYTHONPATH so "import app" works
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import create_app, db

app = create_app()

with app.app_context():
    db.create_all()
    print("Database tables created.")
