# models.py

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(200))
    role = db.Column(db.String(20))  # admin / operator / viewer

class AUV(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))

class Pairing(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    auv_id = db.Column(db.Integer)

class Telemetry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, server_default=db.func.now())

    x = db.Column(db.Float)
    y = db.Column(db.Float)
    z = db.Column(db.Float)

    battery = db.Column(db.Float)
    plastic = db.Column(db.Boolean)
    fishes = db.Column(db.Integer)

    temperature = db.Column(db.Float)
    turbidity = db.Column(db.Float)

class PollutionHotspot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    x = db.Column(db.Float)
    z = db.Column(db.Float)
    intensity = db.Column(db.Integer, default=1)
