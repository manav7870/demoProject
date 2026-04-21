from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(100), default='User')
    age           = db.Column(db.Integer, default=25)
    weight        = db.Column(db.Float, default=70)   # kg
    height        = db.Column(db.Float, default=170)  # cm
    calorie_goal  = db.Column(db.Integer, default=2000)

    def bmr(self):
        # Mifflin-St Jeor for male (simple default)
        return round(10 * self.weight + 6.25 * self.height - 5 * self.age + 5)

class Meal(db.Model):
    id       = db.Column(db.Integer, primary_key=True)
    name     = db.Column(db.String(200), nullable=False)
    calories = db.Column(db.Integer, nullable=False)
    protein  = db.Column(db.Float, default=0)
    carbs    = db.Column(db.Float, default=0)
    fat      = db.Column(db.Float, default=0)
    date     = db.Column(db.Date, nullable=False)

class Workout(db.Model):
    id              = db.Column(db.Integer, primary_key=True)
    exercise        = db.Column(db.String(200), nullable=False)
    sets            = db.Column(db.Integer, default=0)
    reps            = db.Column(db.Integer, default=0)
    weight_kg       = db.Column(db.Float, default=0)
    calories_burned = db.Column(db.Integer, default=0)
    date            = db.Column(db.Date, nullable=False)

class Sleep(db.Model):
    id        = db.Column(db.Integer, primary_key=True)
    bed_time  = db.Column(db.String(5), nullable=False)   # "HH:MM"
    wake_time = db.Column(db.String(5), nullable=False)
    date      = db.Column(db.Date, nullable=False)

    def duration(self):
        fmt = '%H:%M'
        bed  = datetime.strptime(self.bed_time, fmt)
        wake = datetime.strptime(self.wake_time, fmt)
        diff = (wake - bed).seconds / 3600
        if diff < 0:
            diff += 24
        return diff
