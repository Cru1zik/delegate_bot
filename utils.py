import re
from datetime import datetime
from database import Session, Participant



def validate_phone(phone):
    digits = re.sub(r'\D', '', phone)
    return len(digits) == 11 and digits.startswith('7')


def format_phone(phone):
    digits = re.sub(r'\D', '', phone)
    if digits.startswith('8'):
        digits = '7' + digits[1:]
    return f"+7{digits[1:]}" if digits.startswith('7') else phone


def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_date(date_str):
    try:
        datetime.strptime(date_str, '%d.%m.%Y')
        return True
    except:
        return False


def is_participant_approved(user_id):
    db = Session()
    try:
        participant = db.query(Participant).filter_by(user_id=user_id).first()
        if not participant:
            return False
        return participant.status == 'approved'
    finally:
        db.close()