from fastapi import APIRouter

router = APIRouter()


@router.get("/{election_id}/results")
async def get_results(election_id: int):
    return {
        "message": "Election results endpoint created",
        "election_id": election_id
    }