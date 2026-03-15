def basic_schedule_validator(date: str, time: str) -> bool:
    return bool(date.strip()) and bool(time.strip())
