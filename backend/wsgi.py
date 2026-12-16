import os

from app import create_app
from app.extensions import db, socketio
from app.services.seed_service import seed_database

app = create_app(os.getenv("FLASK_ENV", "development"))


def bootstrap():
    with app.app_context():
        db.create_all()
        seed_database()


if __name__ == "__main__":
    bootstrap()
    socketio.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "5000")), allow_unsafe_werkzeug=True)
