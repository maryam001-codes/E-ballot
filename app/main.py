from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from app.auth import router as auth_router
from app.elections import router as elections_router
from app.voting import router as voting_router
from app.results import router as results_router
from app.candidates import router as candidates_router


BASE_DIR = Path(__file__).resolve().parent.parent

app = FastAPI(title="E-Ballot")

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)

templates = Jinja2Templates(directory=BASE_DIR / "templates")


@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={}
    )

app.include_router(auth_router)
app.include_router(elections_router, prefix="/elections", tags=["Elections"])
app.include_router(voting_router, prefix="/elections", tags=["Voting"])
app.include_router(results_router, prefix="/elections", tags=["Results"])
app.include_router(candidates_router, prefix="/candidates", tags=["Candidates"]
)