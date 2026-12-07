from sqlalchemy import inspect, text
from app.database import Base, engine, SessionLocal
from app.models import User, Election, Candidate
from app.security import hash_password

DEMO_ACCOUNTS = [
    ("Chinedu Okafor", "voter@demo.eballot", "VoterDemo123", "voter", "EB-NG-00418", "Enugu State", "Nsukka LGA"),
    ("Zainab Bello", "candidate@demo.eballot", "CandidateDemo123", "candidate", None, "Enugu State", "Nsukka LGA"),
    ("Amina Yusuf", "admin@demo.eballot", "AdminDemo123", "admin", None, "Abuja FCT", "Abuja Municipal Area Council"),
]

def migrate_existing_schema():
    """Additive migration for columns introduced after the original starter schema."""
    additions = {
        "users": {
            "voter_id": "VARCHAR(30)",
            "state": "VARCHAR(80) DEFAULT 'Abuja FCT'",
            "constituency": "VARCHAR(120) DEFAULT 'Abuja Municipal Area Council'",
            "is_verified": "BOOLEAN DEFAULT TRUE",
        },
        "elections": {
            "state": "VARCHAR(80) DEFAULT 'Abuja FCT'",
            "constituency": "VARCHAR(120) DEFAULT 'All eligible voters'",
            "opens_at": "VARCHAR(30) DEFAULT '07/12/2026 08:00'",
            "closes_at": "VARCHAR(30) DEFAULT '07/12/2026 17:00'",
            "instructions": "TEXT DEFAULT 'Select one approved candidate. Review your choice before submission.'",
        },
        "candidates": {
            "affiliation": "VARCHAR(120) DEFAULT 'Independent'",
            "headline": "VARCHAR(180) DEFAULT ''",
            "priorities": "TEXT DEFAULT ''",
            "status": "VARCHAR(30) DEFAULT 'approved'",
            "user_id": "INTEGER",
        },
    }
    inspector = inspect(engine)
    with engine.begin() as connection:
        existing_tables = set(inspector.get_table_names())
        for table, columns in additions.items():
            if table not in existing_tables:
                continue
            existing_columns = {column["name"] for column in inspect(engine).get_columns(table)}
            for column, definition in columns.items():
                if column not in existing_columns:
                    connection.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {definition}"))


def seed_database():
    Base.metadata.create_all(bind=engine)
    migrate_existing_schema()
    db = SessionLocal()
    try:
        for name, email, password, role, voter_id, state, constituency in DEMO_ACCOUNTS:
            if not db.query(User).filter_by(email=email).first():
                db.add(User(full_name=name, email=email, password_hash=hash_password(password), role=role, voter_id=voter_id, state=state, constituency=constituency))
        db.commit()
        if not db.query(Election).first():
            election = Election(title="Enugu State Local Council Chairmanship Election", description="Select one approved candidate for Nsukka Local Government Area Council Chair.", state="Enugu State", constituency="Nsukka LGA", opens_at="07/12/2026 · 08:00", closes_at="07/12/2026 · 17:00", status="open")
            db.add(election); db.flush()
            candidate_user = db.query(User).filter_by(email="candidate@demo.eballot").first()
            for index, (name, affiliation, manifesto) in enumerate([
                ("Zainab Bello", "Civic Renewal Accord", "Primary healthcare clinic rehabilitation, solar-powered community boreholes, and monthly council expenditure ledgers."),
                ("Ibrahim Musa", "United Progress Front", "Rural feeder road maintenance, agricultural cooperative grants, and vocational training centres."),
                ("Tunde Adeyemi", "Independent", "Public primary school upgrades, market sanitation, and transparent ward procurement."),
                ("Maryam Qozeem", "People's Democratic Coalition", "Maternal health access, youth digital literacy hubs, and local market micro-credit."),
            ]):
                db.add(Candidate(full_name=name, affiliation=affiliation, manifesto=manifesto, election_id=election.id, status="approved", user_id=candidate_user.id if index == 0 and candidate_user else None))
            db.commit()
    finally:
        db.close()
