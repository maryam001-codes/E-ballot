from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base

def utc_now():
    return datetime.now(timezone.utc)

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column("hashed_password", String(255), nullable=False)
    role = Column(String(20), nullable=False, default="voter")
    voter_id = Column(String(30), unique=True, nullable=True)
    state = Column(String(80), default="Abuja FCT")
    constituency = Column(String(120), default="Abuja Municipal Area Council")
    is_verified = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)
    candidate_profile = relationship("Candidate", back_populates="user", uselist=False)

class Election(Base):
    __tablename__ = "elections"
    id = Column(Integer, primary_key=True)
    title = Column(String(150), nullable=False)
    description = Column(Text, default="")
    state = Column(String(80), default="Abuja FCT")
    constituency = Column(String(120), default="All eligible voters")
    opens_at = Column(String(30), default="07/12/2026 08:00")
    closes_at = Column(String(30), default="07/12/2026 17:00")
    status = Column(String(30), default="draft")
    instructions = Column(Text, default="Select one approved candidate. Review your choice before submitting.")
    created_at = Column(DateTime(timezone=True), default=utc_now)
    candidates = relationship("Candidate", back_populates="election", cascade="all, delete-orphan")

class Candidate(Base):
    __tablename__ = "candidates"
    id = Column(Integer, primary_key=True)
    full_name = Column(String(100), nullable=False)
    affiliation = Column(String(120), default="Independent")
    headline = Column(String(180), default="")
    manifesto = Column(Text, default="")
    priorities = Column(Text, default="")
    status = Column(String(30), default="approved")
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, unique=True)
    election_id = Column(Integer, ForeignKey("elections.id"), nullable=False)
    user = relationship("User", back_populates="candidate_profile")
    election = relationship("Election", back_populates="candidates")

class Ballot(Base):
    """Anonymous ballot record. Deliberately contains no voter/user identifier."""
    __tablename__ = "ballots"
    id = Column(Integer, primary_key=True)
    election_id = Column(Integer, ForeignKey("elections.id"), nullable=False, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)
    cast_at = Column(DateTime(timezone=True), default=utc_now)

class VoteReceipt(Base):
    """Participation record stores a receipt code, never the selected candidate."""
    __tablename__ = "vote_receipts"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    election_id = Column(Integer, ForeignKey("elections.id"), nullable=False)
    receipt_code = Column(String(40), unique=True, nullable=False)
    submitted_at = Column(DateTime(timezone=True), default=utc_now)
    __table_args__ = (UniqueConstraint("user_id", "election_id", name="one_receipt_per_user_election"),)
