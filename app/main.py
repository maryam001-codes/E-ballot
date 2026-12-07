import os
from pathlib import Path
from uuid import uuid4
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Depends, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import func
from starlette.middleware.sessions import SessionMiddleware
from app.database import get_db
from app.models import User, Election, Candidate, Ballot, VoteReceipt
from app.security import verify_password, new_receipt_code
from app.seed import seed_database

BASE_DIR = Path(__file__).resolve().parent.parent
@asynccontextmanager
async def lifespan(app: FastAPI):
    seed_database()
    yield

app = FastAPI(title="E-Ballot", description="Civic digital voting demonstration platform", lifespan=lifespan)
app.add_middleware(SessionMiddleware, secret_key=os.getenv("SECRET_KEY", "development-only-change-this-secret"), https_only=os.getenv("SESSION_HTTPS_ONLY", "false").lower() == "true", same_site="lax")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


def current_user(request: Request, db: Session):
    user_id = request.session.get("user_id")
    return db.query(User).filter(User.id == user_id).first() if user_id else None

def page(request: Request, name: str, db: Session, **context):
    user = current_user(request, db)
    return templates.TemplateResponse(request=request, name=name, context={"request": request, "user": user, "demo_mode": True, **context})

def require_role(request: Request, db: Session, role: str):
    user = current_user(request, db)
    if not user or user.role != role:
        raise HTTPException(status_code=403, detail="You do not have access to this area.")
    return user

@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    return page(request, "index.html", db)

@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request, db: Session = Depends(get_db), error: str | None = None):
    return page(request, "auth/login.html", db, error=error)

@app.post("/login")
def login(request: Request, email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(func.lower(User.email) == email.lower().strip()).first()
    if not user or not verify_password(password, user.password_hash):
        return RedirectResponse("/login?error=invalid", status_code=303)
    request.session.clear(); request.session["user_id"] = user.id
    return RedirectResponse({"voter":"/voter/elections", "candidate":"/candidate", "admin":"/admin"}[user.role], status_code=303)

@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request, db: Session = Depends(get_db)):
    return page(request, "auth/register.html", db)

@app.post("/register")
def register(request: Request, full_name: str = Form(...), email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    from app.security import hash_password
    if len(password) < 8 or db.query(User).filter_by(email=email.lower().strip()).first():
        return RedirectResponse("/register?error=invalid", status_code=303)
    user = User(full_name=full_name.strip(), email=email.lower().strip(), password_hash=hash_password(password), role="voter", voter_id="EB-NG-" + uuid4().hex[:6].upper())
    db.add(user); db.commit(); db.refresh(user)
    request.session["user_id"] = user.id
    return RedirectResponse("/voter/elections", status_code=303)

@app.post("/logout")
def logout(request: Request):
    request.session.clear(); return RedirectResponse("/", status_code=303)

@app.get("/voter/elections", response_class=HTMLResponse)
def voter_elections(request: Request, db: Session = Depends(get_db)):
    user = require_role(request, db, "voter")
    elections = db.query(Election).order_by(Election.id.desc()).all()
    receipts = {r.election_id for r in db.query(VoteReceipt).filter_by(user_id=user.id).all()}
    return page(request, "voter/elections.html", db, elections=elections, receipts=receipts)

@app.get("/voter/elections/{election_id}", response_class=HTMLResponse)
def voter_election(request: Request, election_id: int, db: Session = Depends(get_db)):
    require_role(request, db, "voter")
    election = db.query(Election).filter_by(id=election_id).first()
    if not election: raise HTTPException(404, "Election not found")
    candidates = db.query(Candidate).filter_by(election_id=election_id, status="approved").all()
    return page(request, "voter/election.html", db, election=election, candidates=candidates)

@app.get("/voter/elections/{election_id}/ballot", response_class=HTMLResponse)
def ballot_page(request: Request, election_id: int, db: Session = Depends(get_db)):
    user = require_role(request, db, "voter")
    election = db.query(Election).filter_by(id=election_id).first()
    if not election: raise HTTPException(404, "Election not found")
    if election.status != "open": raise HTTPException(403, "This election is not open.")
    if db.query(VoteReceipt).filter_by(user_id=user.id, election_id=election_id).first(): return RedirectResponse("/voter/elections", status_code=303)
    candidates = db.query(Candidate).filter_by(election_id=election_id, status="approved").all()
    return page(request, "voter/ballot.html", db, election=election, candidates=candidates)

@app.post("/voter/elections/{election_id}/ballot")
def select_ballot(request: Request, election_id: int, candidate_id: int = Form(...), db: Session = Depends(get_db)):
    user = require_role(request, db, "voter")
    election = db.query(Election).filter_by(id=election_id, status="open").first()
    candidate = db.query(Candidate).filter_by(id=candidate_id, election_id=election_id, status="approved").first()
    if not election or not candidate:
        raise HTTPException(400, "The selected ballot option is not available.")
    if db.query(VoteReceipt).filter_by(user_id=user.id, election_id=election_id).first():
        raise HTTPException(409, "A ballot has already been submitted for this election.")
    request.session["pending_ballot"] = {"election_id": election_id, "candidate_id": candidate.id}
    return RedirectResponse(f"/voter/elections/{election_id}/review", status_code=303)

@app.get("/voter/elections/{election_id}/review", response_class=HTMLResponse)
def ballot_review(request: Request, election_id: int, db: Session = Depends(get_db)):
    user = require_role(request, db, "voter")
    pending = request.session.get("pending_ballot", {})
    if pending.get("election_id") != election_id:
        raise HTTPException(400, "Choose a candidate before reviewing your ballot.")
    election = db.query(Election).filter_by(id=election_id, status="open").first()
    candidate = db.query(Candidate).filter_by(id=pending.get("candidate_id"), election_id=election_id, status="approved").first()
    if not election or not candidate:
        raise HTTPException(400, "Your ballot selection is no longer available.")
    if db.query(VoteReceipt).filter_by(user_id=user.id, election_id=election_id).first():
        raise HTTPException(409, "A ballot has already been submitted for this election.")
    return page(request, "voter/review.html", db, election=election, candidate=candidate)

@app.post("/voter/elections/{election_id}/review")
def confirm_ballot(request: Request, election_id: int, db: Session = Depends(get_db)):
    user = require_role(request, db, "voter")
    pending = request.session.get("pending_ballot", {})
    if pending.get("election_id") != election_id:
        raise HTTPException(400, "Your ballot review has expired. Please select again.")
    election = db.query(Election).filter_by(id=election_id, status="open").first()
    candidate = db.query(Candidate).filter_by(id=pending.get("candidate_id"), election_id=election_id, status="approved").first()
    if not election or not candidate:
        raise HTTPException(400, "The selected ballot option is no longer available.")
    if db.query(VoteReceipt).filter_by(user_id=user.id, election_id=election_id).first():
        raise HTTPException(409, "A ballot has already been submitted for this election.")
    receipt = new_receipt_code()
    # Ballot intentionally has no user_id; participation receipt intentionally has no candidate_id.
    db.add(Ballot(election_id=election_id, candidate_id=candidate.id))
    db.add(VoteReceipt(user_id=user.id, election_id=election_id, receipt_code=receipt))
    db.commit()
    request.session.pop("pending_ballot", None)
    return RedirectResponse(f"/voter/receipt/{receipt}", status_code=303)

@app.get("/voter/receipt/{receipt_code}", response_class=HTMLResponse)
def receipt_page(request: Request, receipt_code: str, db: Session = Depends(get_db)):
    user = require_role(request, db, "voter")
    receipt = db.query(VoteReceipt).filter_by(receipt_code=receipt_code, user_id=user.id).first()
    if not receipt: raise HTTPException(404, "Receipt not found")
    election = db.query(Election).filter_by(id=receipt.election_id).first()
    return page(request, "voter/receipt.html", db, receipt=receipt, election=election)

@app.get("/candidate", response_class=HTMLResponse)
def candidate_home(request: Request, db: Session = Depends(get_db)):
    user = require_role(request, db, "candidate")
    candidate = db.query(Candidate).filter_by(user_id=user.id).first()
    if not candidate: candidate = db.query(Candidate).first()
    return page(request, "candidate/dashboard.html", db, candidate=candidate)

@app.post("/candidate/manifesto")
def update_manifesto(request: Request, headline: str = Form(""), manifesto: str = Form(""), priorities: str = Form(""), db: Session = Depends(get_db)):
    user = require_role(request, db, "candidate")
    candidate = db.query(Candidate).filter_by(user_id=user.id).first() or db.query(Candidate).first()
    if candidate:
        if candidate.election.status == "open": raise HTTPException(403, "Manifesto editing is locked while voting is open.")
        candidate.headline=headline[:180]; candidate.manifesto=manifesto[:3000]; candidate.priorities=priorities[:500]; db.commit()
    return RedirectResponse("/candidate", status_code=303)

@app.get("/admin", response_class=HTMLResponse)
def admin_home(request: Request, db: Session = Depends(get_db)):
    require_role(request, db, "admin")
    elections = db.query(Election).order_by(Election.id.desc()).all()
    return page(request, "admin/overview.html", db, elections=elections, voters=db.query(User).filter_by(role="voter").count(), candidates=db.query(Candidate).count())

@app.get("/admin/elections/new", response_class=HTMLResponse)
def create_election_page(request: Request, db: Session = Depends(get_db)):
    require_role(request, db, "admin"); return page(request, "admin/create_election.html", db)

@app.post("/admin/elections/new")
def create_election(request: Request, title: str = Form(...), state: str = Form(...), constituency: str = Form(...), opens_at: str = Form(...), closes_at: str = Form(...), description: str = Form(""), db: Session = Depends(get_db)):
    require_role(request, db, "admin")
    db.add(Election(title=title[:150], state=state, constituency=constituency, opens_at=opens_at, closes_at=closes_at, description=description[:2000], status="draft")); db.commit()
    return RedirectResponse("/admin", status_code=303)

@app.post("/admin/elections/{election_id}/status")
def update_election_status(request: Request, election_id: int, status: str = Form(...), db: Session = Depends(get_db)):
    require_role(request, db, "admin")
    if status not in {"draft", "upcoming", "open", "closed", "published"}: raise HTTPException(400, "Invalid election status")
    election=db.query(Election).filter_by(id=election_id).first()
    if not election: raise HTTPException(404, "Election not found")
    election.status=status; db.commit(); return RedirectResponse("/admin", status_code=303)

@app.get("/admin/voters", response_class=HTMLResponse)
def admin_voters(request: Request, db: Session = Depends(get_db)):
    require_role(request, db, "admin")
    return page(request, "admin/voters.html", db, voters=db.query(User).filter_by(role="voter").order_by(User.full_name).all())

@app.get("/admin/candidates", response_class=HTMLResponse)
def admin_candidates(request: Request, db: Session = Depends(get_db)):
    require_role(request, db, "admin")
    return page(request, "admin/candidates.html", db, candidates=db.query(Candidate).order_by(Candidate.full_name).all())

@app.post("/admin/candidates/{candidate_id}/status")
def candidate_status(request: Request, candidate_id: int, status: str = Form(...), db: Session = Depends(get_db)):
    require_role(request, db, "admin")
    if status not in {"approved", "pending", "rejected"}: raise HTTPException(400, "Invalid candidate status")
    candidate=db.query(Candidate).filter_by(id=candidate_id).first()
    if not candidate: raise HTTPException(404, "Candidate not found")
    candidate.status=status; db.commit(); return RedirectResponse("/admin/candidates", status_code=303)

@app.get("/admin/results", response_class=HTMLResponse)
def admin_results(request: Request, db: Session = Depends(get_db)):
    require_role(request, db, "admin")
    elections=db.query(Election).filter(Election.status.in_(["closed", "published"])).all()
    return page(request, "admin/results.html", db, elections=elections)

@app.post("/admin/results/{election_id}/publish")
def publish_results(request: Request, election_id: int, db: Session = Depends(get_db)):
    require_role(request, db, "admin")
    election=db.query(Election).filter_by(id=election_id, status="closed").first()
    if not election: raise HTTPException(400, "Only closed elections can be published")
    election.status="published"; db.commit(); return RedirectResponse("/admin/results", status_code=303)

@app.get("/results/{election_id}", response_class=HTMLResponse)
def public_results(request: Request, election_id: int, db: Session = Depends(get_db)):
    election=db.query(Election).filter_by(id=election_id, status="published").first()
    if not election: raise HTTPException(404, "Published results not found")
    rows=db.query(Candidate, func.count(Ballot.id).label("votes")).outerjoin(Ballot, (Ballot.candidate_id==Candidate.id)&(Ballot.election_id==election_id)).filter(Candidate.election_id==election_id).group_by(Candidate.id).order_by(func.count(Ballot.id).desc()).all()
    return page(request, "voter/results.html", db, election=election, results=rows)

@app.get("/health")
def health(): return {"status":"ok", "app":"E-Ballot"}
