def calculate_life_score(sleep_hours, work_hours, screen_time, exercise_minutes, social_interaction, pred_productivity, pred_burnout):
    """
    Calculate a comprehensive Life Score out of 100 based on standard health metrics.
    """
    score = 100
    
    # Deductions
    if sleep_hours < 7:
        score -= (7 - sleep_hours) * 5
    if screen_time > 6:
        score -= (screen_time - 6) * 3
    if exercise_minutes < 30:
        score -= (30 - exercise_minutes) * 0.5
    if social_interaction < 5:
        score -= (5 - social_interaction) * 2
        
    # ML Factor Adjustments
    if pred_burnout == 1:
        score -= 15
    
    score += (pred_productivity - 50) * 0.2
    
    return max(0, min(100, int(score)))

def generate_recommendations(sleep_hours, work_hours, screen_time, exercise_minutes, social_interaction, pred_productivity, pred_burnout, pred_expense):
    """
    Generate personalized text recommendations based on inputs and ML predictions.
    """
    recs = []
    
    # Burnout Logic
    if pred_burnout == 1:
        recs.append("🚨 HIGH BURNOUT RISK DETECTED: Your current stats strongly correlate with burnout. Please consider taking a rest day immediately.")
        if sleep_hours < 6:
            recs.append("💡 SLEEP DEFICIT: Sleeping less than 6 hours is heavily spiking your burnout risk. Aim for at least 7.5 hours tonight.")
    
    # Productivity Logic
    if pred_productivity < 65:
        if screen_time > 7:
            recs.append("📱 DIGITAL FATIGUE: High screen time is dragging down your predicted productivity. We recommend a 1-hour digital detox before work.")
        if exercise_minutes < 20:
            recs.append("🏃‍♂️ PHYSICAL STAGNATION: Adding just 15 minutes of cardio can boost your predicted productivity score by up to 5 points.")
    else:
         recs.append("✅ PRODUCTIVITY PEAK: Keep up your current routine! You are operating at high cognitive output.")
            
    # Expense Warning
    if pred_expense > 800:
         recs.append(f"💰 SPENDING ALERT: Our time-series model predicts a high expense cycle coming up (Expected ~₹{pred_expense:.0f}). Watch your budget!")
         
    # Social Check
    if social_interaction < 4:
         recs.append("🤝 ISOLATION FLAG: Low social interaction might be flatlining your mood. Reach out to a friend or colleague today.")
         
    return recs
