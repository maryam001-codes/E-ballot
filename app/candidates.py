from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def get_candidates():
    return {
        "message": "List of candidates"
    }


@router.get("/{candidate_id}")
async def get_candidate(candidate_id: int):
    return {
        "message": "Candidate details",
        "candidate_id": candidate_id
    }


@router.post("/")
async def create_candidate():
    return {
        "message": "Candidate creation endpoint"
    }


@router.put("/{candidate_id}")
async def update_candidate(candidate_id: int):
    return {
        "message": "Candidate update endpoint",
        "candidate_id": candidate_id
    }


@router.delete("/{candidate_id}")
async def delete_candidate(candidate_id: int):
    return {
        "message": "Candidate deletion endpoint",
        "candidate_id": candidate_id
    }