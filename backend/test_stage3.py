import os
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from app import create_app
from models import Category, GymClass, Room, db
from sqlalchemy import event


class Stage3Tests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tempdir.name, 'test.db')
        with patch.dict(os.environ, {'DATABASE_URL': 'sqlite:///' + self.path}):
            self.app = create_app()
        self.app.config['TESTING'] = True
        self.context = self.app.app_context()
        self.context.push()
        db.create_all()
        db.session.add_all([Room(name='Studio A'), Category(name='Strength')])
        db.session.commit()
        self.client = self.app.test_client()
        self.data = {'name': 'Strength', 'starts_at': '2026-12-11T10:00',
                     'duration': 60, 'capacity': 20, 'room_id': 1, 'category_id': 1}

    def tearDown(self):
        db.session.remove()
        db.engine.dispose()
        self.context.pop()
        self.tempdir.cleanup()

    def test_create_update_delete_report_and_injection(self):
        payload = "Strength'); DROP TABLE room; --"
        created = self.client.post('/api/classes', json={**self.data, 'name': payload})
        self.assertEqual(created.status_code, 201)
        class_id = created.get_json()['id']
        self.assertEqual(created.get_json()['name'], payload)
        self.assertEqual(self.client.get('/api/options').get_json()['rooms'][0]['name'], 'Studio A')
        self.assertEqual(self.client.get('/api/report?room_id=1').get_json()['total_capacity'], 20)
        response = self.client.put(f'/api/classes/{class_id}', json={**self.data, 'capacity': 25})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.get('/api/report?room_id=1&category_id=1').get_json()['total_capacity'], 25)
        self.assertEqual(self.client.delete(f'/api/classes/{class_id}').status_code, 204)
        self.assertEqual(self.client.get('/api/report?room_id=1').get_json()['count'], 0)
        self.assertEqual(self.client.get('/api/report?room_id=1%20OR%201=1').status_code, 400)

    def test_validation_does_not_partially_change_record(self):
        class_id = self.client.post('/api/classes', json=self.data).get_json()['id']
        response = self.client.put(f'/api/classes/{class_id}', json={**self.data, 'name': 'Changed', 'room_id': 999})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(db.session.get(GymClass, class_id).name, 'Strength')

    def test_indexes_and_query_plans(self):
        con = sqlite3.connect(self.path)
        try:
            names = {row[1] for row in con.execute('PRAGMA index_list(gym_class)')}
            self.assertTrue({'ix_gym_class_starts_at', 'ix_gym_class_room_start',
                             'ix_gym_class_category_start'}.issubset(names))
            for column, index in [('room_id', 'ix_gym_class_room_start'),
                                  ('category_id', 'ix_gym_class_category_start')]:
                plan = con.execute(f'EXPLAIN QUERY PLAN SELECT * FROM gym_class WHERE {column} = ? AND starts_at >= ? ORDER BY starts_at', (1, '2026-01-01')).fetchall()
                self.assertTrue(any(index in str(row) for row in plan), plan)
        finally:
            con.close()

    def test_uncommitted_changes_are_not_visible_and_rollback(self):
        writer = sqlite3.connect(self.path)
        reader = sqlite3.connect(self.path)
        try:
            writer.execute('BEGIN')
            writer.execute("INSERT INTO room (name) VALUES ('Uncommitted room')")
            self.assertEqual(reader.execute("SELECT count(*) FROM room WHERE name = 'Uncommitted room'").fetchone()[0], 0)
            writer.rollback()
            self.assertEqual(reader.execute("SELECT count(*) FROM room WHERE name = 'Uncommitted room'").fetchone()[0], 0)
        finally:
            writer.close()
            reader.close()

    def test_report_uses_one_snapshot_during_concurrent_write(self):
        self.assertEqual(self.client.post('/api/classes', json=self.data).status_code, 201)
        connection = sqlite3.connect(self.path)
        try:
            connection.execute('PRAGMA journal_mode=WAL')
        finally:
            connection.close()
        engine = db.engine
        inserted = []

        def insert_between_queries(conn, cursor, statement, parameters, context, executemany):
            if 'count(gym_class.id)' in statement.lower() and not inserted:
                inserted.append(True)
                writer = sqlite3.connect(self.path)
                try:
                    writer.execute('INSERT INTO gym_class (name, starts_at, duration, capacity, room_id, category_id) VALUES (?, ?, ?, ?, ?, ?)',
                                   ('Concurrent class', '2026-12-12 10:00:00', 30, 10, 1, 1))
                    writer.commit()
                finally:
                    writer.close()

        event.listen(engine, 'before_cursor_execute', insert_between_queries)
        try:
            report = self.client.get('/api/report').get_json()
            self.assertTrue(inserted)
            self.assertEqual((len(report['classes']), report['count'], report['total_capacity']), (1, 1, 20))
            later = self.client.get('/api/report').get_json()
            self.assertEqual((len(later['classes']), later['count'], later['total_capacity']), (2, 2, 30))
        finally:
            event.remove(engine, 'before_cursor_execute', insert_between_queries)


if __name__ == '__main__':
    unittest.main()
