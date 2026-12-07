# E-Ballot

E-Ballot is a responsive digital-voting **demonstration MVP** built with FastAPI, SQLAlchemy, Jinja2, HTML, CSS, and JavaScript. Its interface is implemented from the supplied Stitch reference screens and `e_ballot_design_system.md`.

## Design reference

The UI follows the Stitch Civic Minimalism system: Forest Green `#244B3B`, Sage Green `#A4B59A`, Muted Gold `#C49A50`, Warm Ivory `#F7F5EE`, Charcoal `#343B36`; Inter typography; Lucide outline icons; 1px borders; 4px/8px spacing; 44px touch targets; responsive mobile/desktop layouts; and matching light/dark surfaces.

## Included workflows

- Public landing page, sign in, and voter demo registration.
- Role-separated voter, candidate, and administrator areas.
- Voter election list, candidate details, ballot selection, and blinded receipt.
- Candidate nomination status and manifesto editing lock while an election is open.
- Administrator election creation/status, voter registry, candidate approval status, and results publication.
- Theme toggle, mobile navigation, accessible labels, and responsive layouts.

## Run locally

Python 3.10+ is recommended.

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000`.

## Demo accounts

| Role | Email | Password |
|---|---|---|
| Voter | `voter@demo.eballot` | `VoterDemo123` |
| Candidate | `candidate@demo.eballot` | `CandidateDemo123` |
| Administrator | `admin@demo.eballot` | `AdminDemo123` |

Demo data is illustrative. Do not use these credentials or the default secret key in a deployed environment.

## Important security boundary

This is a learning/demo MVP, **not a production election system**. The anonymous ballot and participation receipt are stored separately in the application model, but this alone is not a cryptographic anonymity guarantee or an independently audited election protocol. Production use requires specialist security design and independent review, robust identity/eligibility verification, audit logging, key management, threat modelling, operational controls, and legal/regulatory review. Do not use it to run a real public election.

## Database

SQLite is the default so the project can run locally with fewer setup steps. Set `DATABASE_URL` in `.env` to a PostgreSQL connection string when PostgreSQL is configured. A PostgreSQL DB-API driver (for example, `psycopg2-binary`) must be installed separately; it is intentionally excluded from the mobile-friendly base requirements. Startup applies additive column migrations for the original starter schema; keep a database backup before pointing the updated application at an existing database.

## Tests

```bash
python -m pytest -q
```

## Git workflow

The implementation branch is `feature/stitch-complete-mvp`. Never push directly to `main`; review and test the branch before opening a pull request.

## Applying the 20-commit implementation to your existing GitHub repository

1. Back up your local `.env` and any database file. They are intentionally not included in the source ZIP.
2. In your existing repository, make sure the working tree is clean, update `main`, then create the feature branch:

   ```bash
   git status
   git switch main
   git pull origin main
   git switch -c feature/stitch-complete-mvp
   ```

3. Extract the contents of this ZIP into the existing `E-ballot` directory. Do not delete the `.git` directory.
4. Run the commit script from the repository root:

   ```bash
   bash scripts/commit_in_20_steps.sh
   ```

5. Review the history and tests:

   ```bash
   git log --oneline -20
   python -m pytest -q
   ```

6. When you are satisfied, push only the feature branch:

   ```bash
   git push -u origin feature/stitch-complete-mvp
   ```

The script checks that you are not on `main` and creates exactly 20 non-empty commits. It does not push or merge anything.
