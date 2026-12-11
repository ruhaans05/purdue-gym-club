"""Add missing report indexes to an existing database without replacing its data."""
from app import create_app
from models import db, GymClass

app = create_app()
with app.app_context():
    with db.engine.begin() as connection:
        for index in GymClass.__table__.indexes:
            index.create(connection, checkfirst=True)
    print('Report indexes are present.')
