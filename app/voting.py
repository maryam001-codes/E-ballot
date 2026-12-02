from fastapi import APIRouter

router = APIRouter()


@router.post("/{election_id}/vote")
async def cast_vote(election_id: int):
    return {
        "message": "Voting endpoint created",
        "election_id": election_id
    }