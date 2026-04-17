from datetime import datetime
from backend.database import get_medications

def get_due_reminders(user_id: int, window_minutes: int = 15) -> list:
    """Return medications due within ±window_minutes of now."""
    meds = get_medications(user_id)
    now = datetime.now()
    now_mins = now.hour * 60 + now.minute
    due = []
    for med in meds:
        try:
            h, m = map(int, med['time'].split(':'))
            med_mins = h * 60 + m
            diff = abs(now_mins - med_mins)
            if diff <= window_minutes:
                due.append({**med, "diff_minutes": diff, "is_now": diff <= 5})
        except Exception:
            pass
    return due

def format_time_12h(time_str: str) -> str:
    try:
        h, m = map(int, time_str.split(':'))
        suffix = "AM" if h < 12 else "PM"
        h12 = h % 12 or 12
        return f"{h12}:{m:02d} {suffix}"
    except Exception:
        return time_str
