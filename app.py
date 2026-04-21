from flask import Flask, render_template, request, redirect, url_for, flash
from models import db, User, Meal, Workout, Sleep
from datetime import date
import os

app = Flask(__name__)

# Render provides DATABASE_URL for PostgreSQL; fallback to SQLite for local dev
db_url = os.environ.get('DATABASE_URL', 'sqlite:///tracker.db')
if db_url.startswith('postgres://'):
    db_url = db_url.replace('postgres://', 'postgresql://', 1)

app.config['SQLALCHEMY_DATABASE_URI'] = db_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')

db.init_app(app)

with app.app_context():
    db.create_all()
    # Create default user if not exists
    if not User.query.first():
        default_user = User(name='User', calorie_goal=2000, weight=70, height=170, age=25)
        db.session.add(default_user)
        db.session.commit()

# ── Dashboard ──────────────────────────────────────────────────────────────────
@app.route('/')
def dashboard():
    user = User.query.first()
    today = date.today()
    meals = Meal.query.filter_by(date=today).all()
    workouts = Workout.query.filter_by(date=today).all()
    sleep = Sleep.query.filter_by(date=today).first()

    total_calories = sum(m.calories for m in meals)
    total_burned   = sum(w.calories_burned for w in workouts)
    sleep_hours    = sleep.duration() if sleep else 0

    return render_template('dashboard.html', user=user, today=today,
                           meals=meals, workouts=workouts, sleep=sleep,
                           total_calories=total_calories,
                           total_burned=total_burned,
                           sleep_hours=round(sleep_hours, 1))

# ── Diet ───────────────────────────────────────────────────────────────────────
@app.route('/diet')
def diet():
    meals = Meal.query.order_by(Meal.date.desc()).all()
    return render_template('diet.html', meals=meals, today=date.today())

@app.route('/diet/add', methods=['POST'])
def add_meal():
    meal = Meal(
        name=request.form['name'],
        calories=int(request.form['calories']),
        protein=float(request.form.get('protein', 0)),
        carbs=float(request.form.get('carbs', 0)),
        fat=float(request.form.get('fat', 0)),
        date=date.today()
    )
    db.session.add(meal)
    db.session.commit()
    flash('Meal added!', 'success')
    return redirect(url_for('diet'))

@app.route('/diet/delete/<int:id>')
def delete_meal(id):
    db.session.delete(Meal.query.get_or_404(id))
    db.session.commit()
    return redirect(url_for('diet'))

# ── Workout ────────────────────────────────────────────────────────────────────
@app.route('/workout')
def workout():
    workouts = Workout.query.order_by(Workout.date.desc()).all()
    return render_template('workout.html', workouts=workouts, today=date.today())

@app.route('/workout/add', methods=['POST'])
def add_workout():
    w = Workout(
        exercise=request.form['exercise'],
        sets=int(request.form.get('sets', 0)),
        reps=int(request.form.get('reps', 0)),
        weight_kg=float(request.form.get('weight_kg', 0)),
        calories_burned=int(request.form.get('calories_burned', 0)),
        date=date.today()
    )
    db.session.add(w)
    db.session.commit()
    flash('Workout logged!', 'success')
    return redirect(url_for('workout'))

@app.route('/workout/delete/<int:id>')
def delete_workout(id):
    db.session.delete(Workout.query.get_or_404(id))
    db.session.commit()
    return redirect(url_for('workout'))

# ── Sleep ──────────────────────────────────────────────────────────────────────
@app.route('/sleep')
def sleep():
    logs = Sleep.query.order_by(Sleep.date.desc()).all()
    return render_template('sleep.html', logs=logs, today=date.today())

@app.route('/sleep/add', methods=['POST'])
def add_sleep():
    s = Sleep(
        bed_time=request.form['bed_time'],
        wake_time=request.form['wake_time'],
        date=date.today()
    )
    db.session.add(s)
    db.session.commit()
    flash('Sleep logged!', 'success')
    return redirect(url_for('sleep'))

@app.route('/sleep/delete/<int:id>')
def delete_sleep(id):
    db.session.delete(Sleep.query.get_or_404(id))
    db.session.commit()
    return redirect(url_for('sleep'))

# ── Profile ────────────────────────────────────────────────────────────────────
@app.route('/profile', methods=['GET', 'POST'])
def profile():
    user = User.query.first()
    if request.method == 'POST':
        user.name         = request.form['name']
        user.age          = int(request.form['age'])
        user.weight       = float(request.form['weight'])
        user.height       = float(request.form['height'])
        user.calorie_goal = int(request.form['calorie_goal'])
        db.session.commit()
        flash('Profile updated!', 'success')
        return redirect(url_for('profile'))
    return render_template('profile.html', user=user)

if __name__ == '__main__':
    app.run(debug=True)
