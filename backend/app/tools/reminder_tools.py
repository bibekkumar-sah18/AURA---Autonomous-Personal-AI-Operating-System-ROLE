from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from app.tools.base import ToolResult

def parse_relative_time(time_str: str) -> datetime:
    """Helper to convert relative time expressions like 'tomorrow at 9 AM' into a datetime object."""
    now = datetime.now()
    time_str_lower = time_str.lower()
    
    target_date = now
    if "tomorrow" in time_str_lower:
        target_date = now + timedelta(days=1)
    elif "next week" in time_str_lower:
        target_date = now + timedelta(days=7)

    # Set default hour/minute
    hour = 9
    minute = 0
    if "9 am" in time_str_lower or "9:00 am" in time_str_lower:
        hour = 9
    elif "10 am" in time_str_lower:
        hour = 10
    elif "2 pm" in time_str_lower or "14:00" in time_str_lower:
        hour = 14
    elif "5 pm" in time_str_lower:
        hour = 17

    return target_date.replace(hour=hour, minute=minute, second=0, microsecond=0)

def create_reminder_tool(title: str, due_time: str, description: Optional[str] = None) -> ToolResult:
    try:
        due_dt = parse_relative_time(due_time)
        return ToolResult(
            True,
            f"Reminder created for '{title}' scheduled for {due_dt.strftime('%Y-%m-%d %I:%M %p')}",
            data={
                "title": title,
                "due_at": due_dt.isoformat(),
                "description": description or ""
            }
        )
    except Exception as e:
        return ToolResult(False, f"Failed to schedule reminder: {str(e)}", error=str(e))
