from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db

router = APIRouter()


@router.get("/")
def get_elections(db: Session = Depends(get_db)):
    return {"message": "Election management endpoint"}


@router.get("/{election_id}")
def get_election(election_id: int, db: Session = Depends(get_db)):
    return {
        "message": "Retrieve a specific election",
        "election_id": election_id
    }