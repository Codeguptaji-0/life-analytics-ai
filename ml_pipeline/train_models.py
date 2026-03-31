import os
import sys
import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import mean_squared_error, accuracy_score, classification_report
from statsmodels.tsa.holtwinters import ExponentialSmoothing
import warnings
warnings.filterwarnings('ignore')

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_setup import get_session, LifeData

def fetch_data():
    """Fetch data from MySQL using SQLAlchemy."""
    print("Fetching data from DB...")
    session = get_session()
    query = session.query(LifeData).statement
    df = pd.read_sql(query, session.bind)
    session.close()
    return df

def feature_engineering(df):
    """Create features for models."""
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date')
    
    # Target 1: Productivity Score (Regression)
    # Target 2: Burnout Risk (Classification) -> 1 if Stressed/Tired & Productivity < 60, else 0
    df['burnout_risk'] = ((df['mood'].isin(['stressed', 'tired'])) & (df['productivity_score'] < 60)).astype(int)
    
    # Target 3: Next Day Expense (Time Series or Regression)
    # We will use Exponential Smoothing for time series, but let's prep data features anyway
    df['is_weekend'] = df['date'].dt.weekday.map(lambda x: 1 if x >= 5 else 0)
    
    return df

def train_productivity_model(df):
    """Train Random Forest Regressor to predict Productivity Score."""
    print("Training Productivity Predictor (Regression)...")
    
    features = ['sleep_hours', 'work_hours', 'screen_time', 'exercise_minutes', 'social_interaction', 'is_weekend']
    X = df[features]
    y = df['productivity_score']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    preds = model.predict(X_test)
    rmse = np.sqrt(mean_squared_error(y_test, preds))
    print(f"Productivity Model RMSE: {rmse:.2f}")
    
    # Save Model
    model_path = os.path.join(os.path.dirname(__file__), 'productivity_model.joblib')
    joblib.dump(model, model_path)
    print(f"Saved: {model_path}")
    return model

def train_burnout_model(df):
    """Train Logistic Regression to classify Burnout Risk."""
    print("Training Burnout Risk Classifier (Classification)...")
    
    # Features for burnout
    features = ['sleep_hours', 'work_hours', 'screen_time', 'exercise_minutes', 'social_interaction']
    X = df[features]
    y = df['burnout_risk']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    model = LogisticRegression(class_weight='balanced')
    model.fit(X_train, y_train)
    
    preds = model.predict(X_test)
    acc = accuracy_score(y_test, preds)
    print(f"Burnout Model Accuracy: {acc * 100:.2f}%")
    
    model_path = os.path.join(os.path.dirname(__file__), 'burnout_model.joblib')
    joblib.dump(model, model_path)
    print(f"Saved: {model_path}")
    return model

def train_expense_model(df):
    """Train Time Series model for Expense Forecasting."""
    print("Training Expense Forecaster (Time Series)...")
    
    # Daily expense time series
    ts_data = df.set_index('date')['daily_expense'].sort_index()
    # We use Exponential Smoothing to capture weekly seasonality (7 days)
    model = ExponentialSmoothing(ts_data, seasonal_periods=7, trend='add', seasonal='add')
    fit_model = model.fit()
    
    # Save the fitted parameters (statsmodels objects might be large, joblib works fine)
    model_path = os.path.join(os.path.dirname(__file__), 'expense_model.joblib')
    joblib.dump(fit_model, model_path)
    print(f"Saved: {model_path}")
    return fit_model

def run_pipeline():
    df = fetch_data()
    df = feature_engineering(df)
    
    train_productivity_model(df)
    train_burnout_model(df)
    train_expense_model(df)
    print("All models trained and saved successfully.")

if __name__ == "__main__":
    run_pipeline()
