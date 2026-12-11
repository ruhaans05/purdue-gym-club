import os
from datetime import datetime, date, time
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from sqlalchemy import select, func, text
from models import db, Room, Category, GymClass

load_dotenv()

def create_app():
    app = Flask('gym_booking', instance_path=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance'))
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///gym.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)

    @app.get('/api/health')
    def health():
        db.session.execute(text('SELECT 1'))
        return jsonify(status='ok', db_connected=True)

    @app.get('/api/options')
    def options():
        def items(model):
            return [{'id': x.id, 'name': x.name} for x in db.session.scalars(select(model).order_by(model.name))]
        return jsonify(rooms=items(Room), categories=items(Category))

    def serialize(x):
        return dict(id=x.id, name=x.name, starts_at=x.starts_at.isoformat(timespec='minutes'), duration=x.duration,
                    capacity=x.capacity, room_id=x.room_id, category_id=x.category_id, room=x.room.name, category=x.category.name)

    @app.get('/api/classes')
    def classes():
        return jsonify([serialize(x) for x in db.session.scalars(select(GymClass).order_by(GymClass.starts_at))])

    def assign(item, data):
        name = str(data.get('name', '')).strip()
        starts = datetime.fromisoformat(data.get('starts_at', ''))
        duration, capacity = int(data.get('duration', 0)), int(data.get('capacity', 0))
        room, category = int(data.get('room_id', 0)), int(data.get('category_id', 0))
        if not name or len(name) > 120 or not 1 <= duration <= 1440 or not 1 <= capacity <= 1000:
            raise ValueError('Invalid values')
        if not db.session.get(Room, room) or not db.session.get(Category, category):
            raise ValueError('Invalid selection')
        item.name, item.starts_at, item.duration, item.capacity = name, starts, duration, capacity
        item.room_id, item.category_id = room, category

    @app.post('/api/classes')
    @app.put('/api/classes/<int:item_id>')
    def save_class(item_id=None):
        item = db.get_or_404(GymClass, item_id) if item_id is not None else GymClass()
        try:
            assign(item, request.get_json(silent=True) or {})
        except (ValueError, TypeError):
            db.session.rollback()
            return jsonify(error='Please check the class fields and try again.'), 400
        db.session.add(item)
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        return jsonify(serialize(item)), 200 if item_id else 201

    @app.delete('/api/classes/<int:item_id>')
    def delete_class(item_id):
        db.session.delete(db.get_or_404(GymClass, item_id))
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        return '', 204

    @app.get('/api/report')
    def report():
        filters = []
        try:
            if request.args.get('start'):
                filters.append(GymClass.starts_at >= datetime.combine(date.fromisoformat(request.args['start']), time.min))
            if request.args.get('end'):
                filters.append(GymClass.starts_at <= datetime.combine(date.fromisoformat(request.args['end']), time.max))
            for field in ('room_id', 'category_id'):
                if request.args.get(field):
                    filters.append(getattr(GymClass, field) == int(request.args[field]))
        except ValueError:
            return jsonify(error='Invalid report filter.'), 400
        # sqlite3's legacy transaction mode otherwise leaves SELECTs without a shared snapshot.
        if db.engine.dialect.name == 'sqlite':
            db.session.execute(text('BEGIN'))
        try:
            rows = db.session.scalars(select(GymClass).where(*filters).order_by(GymClass.starts_at)).all()
            count, avg, total = db.session.execute(select(func.count(GymClass.id), func.avg(GymClass.duration), func.sum(GymClass.capacity)).where(*filters)).one()
            result = dict(classes=[serialize(x) for x in rows], count=count,
                          average_duration=round(float(avg), 1) if avg is not None else None,
                          total_capacity=total or 0)
        finally:
            db.session.rollback()
        return jsonify(result)

    return app

if __name__ == '__main__':
    create_app().run(debug=True, port=5000)
