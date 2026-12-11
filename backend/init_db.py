from datetime import datetime
from sqlalchemy import select
from app import create_app
from models import db, Room, Category, GymClass

app = create_app()
with app.app_context():
    db.create_all()
    if not db.session.scalar(select(Room.id).limit(1)):
        db.session.add_all([Room(name='CoRec Studio A'), Room(name='CoRec Studio B'), Room(name='CoRec Cycle Room')])
    if not db.session.scalar(select(Category.id).limit(1)):
        db.session.add_all([Category(name='Strength'), Category(name='Cardio'), Category(name='Low impact')])
    db.session.flush()
    if not db.session.scalar(select(GymClass.id).limit(1)):
        room = db.session.scalar(select(Room).where(Room.name == 'CoRec Studio A'))
        category = db.session.scalar(select(Category).where(Category.name == 'Strength'))
        db.session.add(GymClass(name='Morning Strength', starts_at=datetime(2026, 11, 12, 7, 30), duration=60, capacity=18, room_id=room.id, category_id=category.id))
    db.session.commit()
    print('Database initialized.')
