from datetime import date
from date_model import parse_date, parse_date_range


def resolve_date(text, reference_date=None):
    reference_date = reference_date or date.today()

    d = parse_date(text, reference_date)
    if d:
        return {"type": "single", "date": d}

    r = parse_date_range(text, reference_date)
    if r:
        return {"type": "range", "start": r[0], "end": r[1]}

    return None
