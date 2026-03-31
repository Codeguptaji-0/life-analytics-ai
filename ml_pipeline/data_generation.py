import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import sys
import os
import bcrypt

# Add the parent directory to Python path to import from database
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_setup import get_session, LifeData, User

def generate_synthetic_data(num_days=365):
    """Generate realistic synthetic life data over the past year."""
    print(f"Generating {num_days} days of synthetic data...")
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=num_days - 1)
    
    dates = [start_date + timedelta(days=i) for i in range(num_days)]
    
    data = []
    
    for current_date in dates:
        is_weekend = current_date.weekday() >= 5
        
        # Base distributions (differentiated by weekday vs weekend)
        if is_weekend:
            sleep_hours = max(4.0, min(10.0, np.random.normal(8.0, 1.0)))
            work_hours = max(0.0, min(6.0, np.random.normal(2.0, 2.0)))
            screen_time = max(2.0, min(12.0, np.random.normal(8.0, 2.0)))
            daily_expense = max(100, min(2000, np.random.normal(800, 400)))
            exercise_minutes = max(0, min(120, np.random.normal(45, 30)))
            social_interaction = max(3, min(10, np.random.normal(7, 2)))
        else:
            sleep_hours = max(4.0, min(10.0, np.random.normal(6.5, 1.2)))
            work_hours = max(4.0, min(12.0, np.random.normal(8.0, 1.5)))
            screen_time = max(2.0, min(12.0, np.random.normal(6.0, 2.0)))
            daily_expense = max(50, min(1000, np.random.normal(300, 150)))
            exercise_minutes = max(0, min(90, np.random.normal(30, 20)))
            social_interaction = max(1, min(10, np.random.normal(5, 2)))
        
        # Correlation logic
        productivity_base = 50
        prod_adj = (sleep_hours - 7) * 5 + (exercise_minutes / 10) * 2 - (screen_time - 5) * 2 + (work_hours - 6) * 3
        productivity_score = max(0, min(100, int(productivity_base + prod_adj + np.random.normal(0, 10))))
        
        # Mood determination based on stress factors
        stress_score = (8 - sleep_hours) * 1.5 + (screen_time - 4) * 1.0 + (work_hours - 6) * 1.0 - (exercise_minutes / 15) * 1.0
        
        if stress_score > 8:
            mood = "stressed"
        elif stress_score > 4 and sleep_hours < 6:
            mood = "tired"
        elif stress_score < 2 and productivity_score > 70:
            mood = "happy"
        else:
            mood = np.random.choice(["neutral", "happy", "tired"], p=[0.6, 0.3, 0.1])
            
        data.append({
            "date": current_date,
            "sleep_hours": round(sleep_hours, 1),
            "work_hours": round(work_hours, 1),
            "screen_time": round(screen_time, 1),
            "daily_expense": round(daily_expense, 1),
            "mood": mood,
            "productivity_score": productivity_score,
            "exercise_minutes": int(exercise_minutes),
            "social_interaction": int(social_interaction)
        })
        
    return pd.DataFrame(data)

def seed_database(df):
    """Insert DataFrame into the MySQL database mapping to a default user."""
    print("Connecting to database to insert data...")
    session = get_session()
    
    # Ensure test user exists
    test_user = session.query(User).filter_by(username='test_user').first()
    if not test_user:
        hashed_pw = bcrypt.hashpw('password123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        test_user = User(username='test_user', email='test@example.com', password_hash=hashed_pw)
        session.add(test_user)
        session.commit()
    
    user_id = test_user.id
    print(f"Using Test User (ID: {user_id})")
    
    # Check if data already exists to avoid duplicate entries for this user
    count = session.query(LifeData).filter_by(user_id=user_id).count()
    if count > 0:
        print(f"Database already contains {count} records for this user. Clearing existing data...")
        session.query(LifeData).filter_by(user_id=user_id).delete()
        session.commit()
        print("Existing data cleared.")
        
    try:
        # Bulk insert mapped to user_id
        records = []
        for row in df.to_dict('records'):
            row['user_id'] = user_id
            records.append(LifeData(**row))
            
        session.add_all(records)
        session.commit()
        print(f"Successfully inserted {len(records)} records into MySQL database for Test User.")
    except Exception as e:
        session.rollback()
        print(f"Error inserting data: {e}")
    finally:
        session.close()

if __name__ == "__main__":
    df = generate_synthetic_data(num_days=500)
    
    # Save a local CSV copy for quick EDA without querying DB
    csv_path = os.path.join(os.path.dirname(__file__), "synthetic_life_data.csv")
    df.to_csv(csv_path, index=False)
    print(f"Saved local copy to {csv_path}")
    
    # Insert into DB
    seed_database(df)
