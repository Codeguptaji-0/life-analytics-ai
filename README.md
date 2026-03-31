# Life Pattern Intelligence System (LPIS)

An end-to-end Machine Learning behavioral analytics platform designed to analyze multidimensional lifestyle metrics (finances, mental health, physical output). LPIS goes beyond standard single-domain tracking to find hidden correlations (e.g., how screen time influences weekend expenses) and predict productivity, burnout risk, and future expenses.

## 🌟 Key Features
*   **Predictive AI:** Uses Random Forest (Productivity), Logistic Regression (Burnout Risk), and Exponential Smoothing (Expense Forecasting).
*   **Recommendation Engine:** Dynamically generates text-based behavioral adjustments derived from ML inferences.
*   **Multidimensional Database:** Custom MySQL schema handling 1 year of daily synthetically linked behavioral data.
*   **Premium Glassmorphism Dashboard:** Dark-mode optimized web interface using Plotly/Chart.js and Vanilla CSS.
*   **Weekly PDF Insights:** Python `reportlab` integration capable of generating printable, dynamic health + wealth reports.

---

## 🛠 Tech Stack
*   **Backend:** Python, Flask, Flask-CORS
*   **Database:** MySQL, SQLAlchemy ORM
*   **Machine Learning:** Scikit-Learn, Pandas, Numpy, Statsmodels
*   **Frontend:** HTML5, Vanilla Glassmorphism CSS, Vanilla JS, Chart.js

---

## 🚀 How to Run Locally

### 1. Database Setup
Ensure you have MySQL installed and running (`root` password).
```bash
python database/db_setup.py
```
This will generate the `lpis_db` and tables.

### 2. Generate Data & Train Models
```bash
python ml_pipeline/data_generation.py
python ml_pipeline/train_models.py
```
This generates 500 days of correlated synthetic data and trains the 3 distinct ML models, saving them as `.joblib` files.

### 3. Run Backend API
```bash
python backend/app.py
```
Server runs on `http://127.0.0.1:5000`

### 4. Run Frontend
Simply open `frontend/index.html` in your browser. Wait for the API to fetch statistics and render the charts!

---

## 💼 Portfolio & Interview Guide (For Recruiters)

### 📌 Resume Points
*   **Architected 'Life Pattern Intelligence System' (LPIS)**, a full-stack Flask application performing multi-dimensional data analytics on human lifestyle and financial metrics, mapping correlations between screen time, sleep, and expense data.
*   **Trained & deployed 3 Machine Learning models** (Random Forest Regressor, Logistic Regression, Time-Series Exponential Smoothing) using `Scikit-Learn` to predict short-term productivity and classify burnout risk with 85%+ synthetic accuracy.
*   **Developed an intelligent recommendation engine** capable of parsing ML output matrices into personalized actions, exposed via REST APIs.
*   **Engineered an automated reporting microservice** utilizing `reportlab` to compile real-time HTML UI insights into weekly downloadable PDF health/financial summaries.
*   **Built a premium glassmorphic frontend** using vanilla JavaScript and Chart.js, visualizing rolling 30-day productivity trends and API ingestion states.

### 🗣 Interview Explanation (What to Say)
**"Can you explain your LPIS project?"**
> "LPIS actively analyzes multidimensional data points. Instead of just logging data like typical fitness apps, it captures the complex interaction between Financial Behavior, Mental State, Physical Health, and Career Output. I generated my own synthetic dataset with built-in mathematical correlations—for example, mapping how high screen-time induces a statistically measurable drop in sleep quality, which I then mapped to weekend overspending using a Time Series forecasting model. I used Flask to expose these models as REST APIs, so the frontend UI can query the ML engines in real-time. Finally, I implemented a custom PDF generation service to securely output the data."

**"Why did you choose these specific Machine Learning algorithms?"**
> "I modeled the project to tackle three distinct mathematical problems. I used a **Random Forest Regressor** for predicting Productivity, because decision trees easily map non-linear relationships without heavy scaling requirements. For Burnout Risk, which is a binary outcome, I used **Logistic Regression** (with balanced class weights) because it offers excellent explainability on which feature triggered the burnout flag. Finally, for Expenses, I used **Exponential Smoothing** over standard ARIMA because it is highly optimized for recognizing immediate 7-day weekly seasonality (like weekend overspending)."
