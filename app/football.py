import httpx
from .config import FOOTBALL_API_KEY

BASE = "https://v3.football.api-sports.io"

class FootballAPIError(Exception):
    pass

async def api_get(endpoint: str, params=None):
    if not FOOTBALL_API_KEY:
        raise FootballAPIError("کلید API-Football در تنظیمات وارد نشده است.")
    headers = {"x-apisports-key": FOOTBALL_API_KEY}
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.get(f"{BASE}/{endpoint}", headers=headers, params=params or {})
            response.raise_for_status()
            payload = response.json()
    except httpx.HTTPStatusError as exc:
        raise FootballAPIError(f"خطای API فوتبال: HTTP {exc.response.status_code}") from exc
    except (httpx.HTTPError, ValueError) as exc:
        raise FootballAPIError("ارتباط با API فوتبال ناموفق بود.") from exc
    errors = payload.get("errors")
    if errors:
        raise FootballAPIError(f"API فوتبال خطا داد: {errors}")
    return payload.get("response", [])

async def today_fixtures():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    day = datetime.now(ZoneInfo("UTC")).date().isoformat()
    return await api_get("fixtures", {"date": day, "timezone": TIMEZONE})

async def live_fixtures():
    return await api_get("fixtures", {"live": "all", "timezone": TIMEZONE})

async def fixture_by_id(fixture_id):
    return await api_get("fixtures", {"id": fixture_id, "timezone": TIMEZONE})

async def fixture_stats(fixture_id):
    return await api_get("fixtures/statistics", {"fixture": fixture_id})

async def search_team(name):
    return await api_get("teams", {"search": name})

async def team_recent(team_id, count=5):
    return await api_get("fixtures", {"team": team_id, "last": count, "timezone": TIMEZONE})

def fmt_fixture(item):
    fixture=item.get("fixture", {})
    league=item.get("league", {})
    teams=item.get("teams", {})
    goals=item.get("goals", {})
    status=fixture.get("status", {}).get("short", "—")
    home=teams.get("home", {}).get("name", "نامشخص")
    away=teams.get("away", {}).get("name", "نامشخص")
    gh=goals.get("home")
    ga=goals.get("away")
    score=f"{gh if gh is not None else '-'} - {ga if ga is not None else '-'}"
    return f"⚽ {home}  {score}  {away}\n🏆 {league.get('name','—')} | {status} | شناسه: {fixture.get('id','—')}"

def fmt_stats(stats):
    if not stats:
        return "آمار این مسابقه هنوز از API دریافت نشده است."
    lines=[]
    for team in stats:
        name=team.get("team",{}).get("name","تیم")
        lines.append(f"\n**{name}**")
        for stat in team.get("statistics",[]):
            typ=stat.get("type","")
            val=stat.get("value")
            if typ in ("Shots on Goal","Total Shots","Corner Kicks","Yellow Cards","Red Cards","Ball Possession","Fouls","Offsides"):
                lines.append(f"• {typ}: {val if val is not None else '—'}")
    return "\n".join(lines)
