from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse

router = APIRouter()


@router.post("/login")
async def login(request: Request):
    form_data = await request.form()

    email = form_data.get("email")
    password = form_data.get("password")

    if not email or not password:
        return RedirectResponse(
            url="/?error=missing_fields",
            status_code=303
        )

    return {
        "message": "Login form submitted successfully",
        "email": email
    }