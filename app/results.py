from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Election

router = APIRouter()


@router.get("/{election_id}/results")
def get_results(
    election_id: int,
    db: Session = Depends(get_db)
):
    election = db.query(Election).filter(
        Election.id == election_id
    ).first()

    if election is None:
        raise HTTPException(
            status_code=404,
            detail="Election not found"
        )

    if election.status != "closed":
        raise HTTPException(
            status_code=403,
            detail="Results are not available yet"
        )

    return {
        "election_id": election.id,
        "election_title": election.title,
        "message": "Election results will be calculated here."
    }