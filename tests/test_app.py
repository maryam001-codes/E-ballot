def test_home_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "E-Ballot" in response.text
    assert "Transparent digital elections" in response.text

def test_login_page_loads(client):
    response = client.get("/login")
    assert response.status_code == 200
    assert "Sign in to E-Ballot" in response.text

def test_demo_voter_can_sign_in(client):
    response = client.post("/login", data={"email":"voter@demo.eballot", "password":"VoterDemo123"}, follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/voter/elections"

def test_voter_can_view_elections(client):
    response = client.get("/voter/elections")
    assert response.status_code == 200
    assert "Eligible elections" in response.text

def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_voter_can_review_and_submit_ballot(client):
    ballot_page = client.get("/voter/elections/1/ballot")
    assert ballot_page.status_code == 200
    selected = client.post("/voter/elections/1/ballot", data={"candidate_id": 1}, follow_redirects=False)
    assert selected.status_code == 303
    review = client.get(selected.headers["location"])
    assert review.status_code == 200
    assert "Review your ballot" in review.text
    submitted = client.post("/voter/elections/1/review", follow_redirects=False)
    assert submitted.status_code == 303
    receipt = client.get(submitted.headers["location"])
    assert receipt.status_code == 200
    assert "Ballot choice" in receipt.text
    assert "Zainab Bello" not in receipt.text

def test_voter_cannot_open_admin_area(client):
    response = client.get("/admin")
    assert response.status_code == 403

def test_candidate_and_admin_pages_render(client):
    client.post("/logout")
    candidate_login = client.post("/login", data={"email":"candidate@demo.eballot", "password":"CandidateDemo123"}, follow_redirects=False)
    assert candidate_login.headers["location"] == "/candidate"
    assert client.get("/candidate").status_code == 200
    client.post("/logout")
    admin_login = client.post("/login", data={"email":"admin@demo.eballot", "password":"AdminDemo123"}, follow_redirects=False)
    assert admin_login.headers["location"] == "/admin"
    assert client.get("/admin").status_code == 200
    assert client.get("/admin/voters").status_code == 200
    assert client.get("/admin/candidates").status_code == 200
    assert client.get("/admin/results").status_code == 200
    assert client.get("/admin/elections/new").status_code == 200
    closed = client.post("/admin/elections/1/status", data={"status":"closed"}, follow_redirects=False)
    assert closed.status_code == 303
    pending_results = client.get("/admin/results")
    assert "Verify & publish" in pending_results.text
    published = client.post("/admin/results/1/publish", follow_redirects=False)
    assert published.status_code == 303
    public_results = client.get("/results/1")
    assert public_results.status_code == 200
    assert "Election results" in public_results.text
