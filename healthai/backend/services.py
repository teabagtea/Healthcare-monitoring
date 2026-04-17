from datetime import datetime, date
from backend.database import get_health_data, get_medications

def get_activity_insight(steps: int) -> dict:
    if steps == 0:
        return {"level": "No Data", "color": "#9E9E9E", "icon": "⚪", "message": "No activity recorded yet today."}
    elif steps < 3000:
        return {"level": "Low Activity", "color": "#F44336", "icon": "🔴", "message": "You're quite sedentary. Try a short walk!"}
    elif steps < 7000:
        return {"level": "Moderate Activity", "color": "#FF9800", "icon": "🟡", "message": "Good start! Aim for 10,000 steps."}
    elif steps < 10000:
        return {"level": "Good Activity", "color": "#4CAF50", "icon": "🟢", "message": "Great work! You're close to your goal."}
    else:
        return {"level": "Excellent!", "color": "#2196F3", "icon": "🔵", "message": "Outstanding! You've crushed your step goal!"}

def get_calorie_insight(calories: int) -> dict:
    if calories == 0:
        return {"level": "No Data", "color": "#9E9E9E", "message": "Log your calories to get insights."}
    elif calories < 1200:
        return {"level": "Very Low", "color": "#F44336", "message": "Too few calories. Ensure you're eating enough."}
    elif calories < 1800:
        return {"level": "Moderate", "color": "#FF9800", "message": "Slightly below average. Consider a balanced diet."}
    elif calories <= 2500:
        return {"level": "Healthy Range", "color": "#4CAF50", "message": "Great! You're within a healthy caloric range."}
    else:
        return {"level": "High Intake", "color": "#FF5722", "message": "High caloric intake. Balance with exercise."}

def get_weekly_summary(user_id: int) -> dict:
    data = get_health_data(user_id, limit=7)
    if not data:
        return {"avg_steps": 0, "avg_calories": 0, "avg_water": 0, "avg_sleep": 0, "days_logged": 0}
    
    return {
        "avg_steps": int(sum(d['steps'] for d in data) / len(data)),
        "avg_calories": int(sum(d['calories'] for d in data) / len(data)),
        "avg_water": int(sum(d['water_ml'] for d in data) / len(data)),
        "avg_sleep": round(sum(d['sleep_hours'] for d in data) / len(data), 1),
        "days_logged": len(data)
    }

def check_medication_reminders(user_id: int) -> list:
    meds = get_medications(user_id)
    now = datetime.now()
    current_time = now.strftime("%H:%M")
    current_hour = now.hour
    current_min = now.minute
    reminders = []
    for med in meds:
        try:
            med_hour, med_min = map(int, med['time'].split(':'))
            diff_min = abs((current_hour * 60 + current_min) - (med_hour * 60 + med_min))
            if diff_min <= 15:
                reminders.append({
                    "name": med['name'],
                    "dosage": med['dosage'],
                    "time": med['time'],
                    "urgency": "now" if diff_min <= 5 else "soon"
                })
        except:
            pass
    return reminders

def get_streak(user_id: int) -> int:
    data = get_health_data(user_id, limit=30)
    if not data:
        return 0
    dates = sorted([d['date'] for d in data], reverse=True)
    streak = 0
    today = date.today()
    for i, d in enumerate(dates):
        expected = str(today.replace(day=today.day - i)) if i == 0 else None
        streak += 1
        if i > 0:
            from datetime import timedelta
            prev = datetime.strptime(dates[i-1], "%Y-%m-%d").date()
            curr = datetime.strptime(d, "%Y-%m-%d").date()
            if (prev - curr).days != 1:
                break
    return streak
