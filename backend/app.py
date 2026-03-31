import os
import sys
from datetime import datetime, timedelta
import pandas as pd
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import joblib
import jwt
import bcrypt
from functools import wraps

# Setup paths
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_setup import get_session, LifeData, User
from backend.recommendations import calculate_life_score, generate_recommendations
from reports.report_generator import generate_pdf_report

app = Flask(__name__)
CORS(app)
app.config['SECRET_KEY'] = 'super-secret-lpis-industry-key'

# Load Models
MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'ml_pipeline')
try:
    productivity_model = joblib.load(os.path.join(MODEL_DIR, 'productivity_model.joblib'))
    burnout_model = joblib.load(os.path.join(MODEL_DIR, 'burnout_model.joblib'))
    expense_model = joblib.load(os.path.join(MODEL_DIR, 'expense_model.joblib'))
    MODELS_LOADED = True
except Exception as e:
    print(f"Warning: Models not loaded. Run train_models.py first. Error: {e}")
    MODELS_LOADED = False

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        # Require 'Bearer <token>'
        if 'Authorization' in request.headers:
            parts = request.headers['Authorization'].split()
            if len(parts) == 2 and parts[0] == 'Bearer':
                token = parts[1]
                
        if not token:
            return jsonify({'error': 'Token is missing!'}), 401
            
        try:
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
            session = get_session()
            current_user = session.query(User).filter_by(id=data['user_id']).first()
            session.close()
            if not current_user:
                raise Exception("User not found")
        except Exception as e:
            return jsonify({'error': 'Token is invalid!', 'msg': str(e)}), 401
            
        return f(current_user, *args, **kwargs)
    return decorated

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    
    if not username or not email or not password:
        return jsonify({"error": "Missing required fields"}), 400
        
    session = get_session()
    if session.query(User).filter_by(username=username).first() or session.query(User).filter_by(email=email).first():
        session.close()
        return jsonify({"error": "User already exists"}), 409
        
    hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    new_user = User(username=username, email=email, password_hash=hashed_pw)
    session.add(new_user)
    session.commit()
    session.close()
    
    return jsonify({"message": "User registered successfully!"}), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({"error": "Missing credentials"}), 400
        
    session = get_session()
    user = session.query(User).filter_by(username=username).first()
    session.close()
    
    if user and bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
        token = jwt.encode({
            'user_id': user.id,
            'exp': datetime.utcnow() + timedelta(hours=24)
        }, app.config['SECRET_KEY'], algorithm="HS256")
        
        return jsonify({
            "token": token,
            "username": user.username
        })
        
    return jsonify({"error": "Invalid credentials!"}), 401

@app.route('/api/profile', methods=['GET'])
@token_required
def get_profile(current_user):
    """Fetch user basic details."""
    session = get_session()
    total_logs = session.query(LifeData).filter_by(user_id=current_user.id).count()
    session.close()
    return jsonify({
        "username": current_user.username,
        "email": current_user.email,
        "total_days_logged": total_logs
    })

@app.route('/api/statistics', methods=['GET'])
@token_required
def get_statistics(current_user):
    """Fetch recent data for dashboard charts."""
    session = get_session()
    data = session.query(LifeData).filter_by(user_id=current_user.id).order_by(LifeData.date.desc()).limit(30).all()
    session.close()
    
    if not data:
        return jsonify({
            "dates": [], "sleep": [], "work": [], "productivity": [], "expenses": []
        })
        
    dates = [d.date.strftime('%Y-%m-%d') for d in data]
    sleep = [d.sleep_hours for d in data]
    work = [d.work_hours for d in data]
    productivity = [d.productivity_score for d in data]
    expenses = [d.daily_expense for d in data]
    
    dates.reverse()
    sleep.reverse()
    work.reverse()
    productivity.reverse()
    expenses.reverse()
    
    return jsonify({
        "dates": dates,
        "sleep": sleep,
        "work": work,
        "productivity": productivity,
        "expenses": expenses
    })

@app.route('/api/predict', methods=['POST'])
@token_required
def predict(current_user):
    """Run ML inference on user input and generate recommendations."""
    if not MODELS_LOADED:
        return jsonify({"error": "Models not available"}), 500
        
    data = request.json
    
    sleep_hours = float(data.get('sleep_hours', 7))
    work_hours = float(data.get('work_hours', 8))
    screen_time = float(data.get('screen_time', 6))
    exercise_minutes = int(data.get('exercise_minutes', 30))
    social_interaction = int(data.get('social_interaction', 5))
    is_weekend = 1 if datetime.now().weekday() >= 5 else 0
    
    prod_features = pd.DataFrame([[sleep_hours, work_hours, screen_time, exercise_minutes, social_interaction, is_weekend]], 
                                 columns=['sleep_hours', 'work_hours', 'screen_time', 'exercise_minutes', 'social_interaction', 'is_weekend'])
    pred_productivity = productivity_model.predict(prod_features)[0]
    
    burnout_features = pd.DataFrame([[sleep_hours, work_hours, screen_time, exercise_minutes, social_interaction]], 
                                    columns=['sleep_hours', 'work_hours', 'screen_time', 'exercise_minutes', 'social_interaction'])
    pred_burnout = burnout_model.predict(burnout_features)[0]
    
    try:
        pred_expense = expense_model.forecast(1).values[0]
    except:
        pred_expense = 500 
        
    score = calculate_life_score(sleep_hours, work_hours, screen_time, exercise_minutes, social_interaction, pred_productivity, pred_burnout)
    recs = generate_recommendations(sleep_hours, work_hours, screen_time, exercise_minutes, social_interaction, pred_productivity, pred_burnout, pred_expense)
    
    response = {
        "predicted_productivity": round(pred_productivity, 2),
        "burnout_risk": int(pred_burnout),
        "predicted_expense": round(pred_expense, 2),
        "life_score": score,
        "recommendations": recs
    }
    
    # Save this input to `LifeData` for `current_user` so their charts/history populates
    try:
        session = get_session()
        # Ensure we don't violate the unique (user_id, date) constraint 
        # By either updating today's log or creating a new one
        today_date = datetime.now().date()
        existing_log = session.query(LifeData).filter_by(user_id=current_user.id, date=today_date).first()
        
        # Approximate mood from prediction for the DB log
        mood_str = "stressed" if pred_burnout == 1 else ("happy" if score > 75 else "neutral")
        
        if existing_log:
            existing_log.sleep_hours = sleep_hours
            existing_log.work_hours = work_hours
            existing_log.screen_time = screen_time
            existing_log.exercise_minutes = exercise_minutes
            existing_log.social_interaction = social_interaction
            existing_log.daily_expense = pred_expense
            existing_log.productivity_score = int(pred_productivity)
            existing_log.mood = mood_str
        else:
            new_log = LifeData(
                user_id=current_user.id,
                date=today_date,
                sleep_hours=sleep_hours,
                work_hours=work_hours,
                screen_time=screen_time,
                daily_expense=pred_expense,
                mood=mood_str,
                productivity_score=int(pred_productivity),
                exercise_minutes=exercise_minutes,
                social_interaction=social_interaction
            )
            session.add(new_log)
            
        session.commit()
        session.close()
    except Exception as e:
        print("Error saving log:", e)
    
    return jsonify(response)

@app.route('/api/generate_report', methods=['POST'])
@token_required
def get_report(current_user):
    """Generate and return a PDF based on the user's latest data."""
    data = request.json
    try:
        score = data.get('life_score', 85)
        recs = data.get('recommendations', ['Keep up the good work!'])
        user_data = data.get('user_data', {})
        current_date = datetime.now().strftime('%Y-%m-%d')
        
        pdf_path = generate_pdf_report(user_data, recs, score, current_date)
        return send_file(pdf_path, as_attachment=True)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
