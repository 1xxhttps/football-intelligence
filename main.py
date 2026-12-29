import os, secrets
from pathlib import Path
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from .db import init_db, connect
from .security import password_hash, password_ok, session_token

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
app = FastAPI(title="Football Intelligence")
app.mount("/static", StaticFiles(directory=str(ROOT / "static")), name="static")
SECRET = os.getenv("APP_SECRET", "unsafe-development-secret")
USERNAME = os.getenv("ADMIN_USERNAME", "admin")
PASSWORD = os.getenv("ADMIN_PASSWORD", "change_this_password")
TOKEN = session_token(SECRET, USERNAME)

@app.on_event("startup")
def startup():
    init_db()

def authorized(request: Request):
    return secrets.compare_digest(request.cookies.get("fi_session", ""), TOKEN)

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    if not authorized(request):
        return RedirectResponse("/login", status_code=303)
    return (ROOT / "templates" / "dashboard.html").read_text(encoding="utf-8")

@app.get("/login", response_class=HTMLResponse)
def login_page():
    return (ROOT / "templates" / "login.html").read_text(encoding="utf-8")

@app.post("/login")
def login(username: str = Form(...), password: str = Form(...)):
    if username != USERNAME or password != PASSWORD:
        return HTMLResponse("نام کاربری یا رمز عبور اشتباه است. <a href='/login'>بازگشت</a>", status_code=401)
    response = RedirectResponse("/", status_code=303)
    response.set_cookie("fi_session", TOKEN, httponly=True, samesite="strict", secure=False, max_age=28800)
    return response

@app.post("/logout")
def logout():
    response = RedirectResponse("/login", status_code=303)
    response.delete_cookie("fi_session")
    return response

@app.get("/api/health")
def health():
    return {"status": "ok", "mode": "demo", "football_api_connected": bool(os.getenv("FOOTBALL_API_KEY"))}

@app.get("/api/overview")
def overview(request: Request):
    if not authorized(request):
        return JSONResponse({"error":"unauthorized"}, status_code=401)
    with connect() as c:
        count = c.execute("SELECT COUNT(*) FROM predictions").fetchone()[0]
    return {"matches_today": 0, "live_matches": 0, "saved_predictions": count, "mode": "demo"}
