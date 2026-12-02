from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Election
from app.schemas import ElectionCreate, ElectionResponse

router = APIRouter()


@router.post("/", response_model=ElectionResponse)
def create_election(
    election_data: ElectionCreate,
    db: Session = Depends(get_db)
):
    new_election = Election(
        title=election_data.title,
        description=election_data.description
    )

    db.add(new_election)
    db.commit()
    db.refresh(new_election)

    return new_election


@router.get("/", response_model=list[ElectionResponse])
def get_elections(db: Session = Depends(get_db)):
    return db.query(Election).all()


@router.get("/{election_id}", response_model=ElectionResponse)
def get_election(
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

    return election