from database import Session, Participant

db = Session()
try:
    participants = db.query(Participant).all()
    print(f"Всего участников: {len(participants)}")

    for p in participants:
        print(f"\nID: {p.id}")
        print(f"  user_id: {p.user_id} (тип: {type(p.user_id)})")
        print(f"  full_name: {p.full_name} (тип: {type(p.full_name)})")
        print(f"  purpose: {p.purpose} (тип: {type(p.purpose)})")
        print(f"  source: {p.source} (тип: {type(p.source)})")
finally:
    db.close()