import datetime

def get_financial_year(dt):
    year = dt.year
    month = dt.month
    if month >= 4:
        start = year % 100
        end = (year + 1) % 100
    else:
        start = (year - 1) % 100
        end = year % 100
    return f"{start:02d}-{end:02d}"


def get_dt_now():
    return datetime.datetime.now()