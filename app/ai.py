import httpx
from .config import GEMINI_API_KEY

async def summarize_match(match_data: dict, stats_text: str = "") -> str:
    if not GEMINI_API_KEY:
        return "کلید Gemini تنظیم نشده؛ آمار خام بالا نمایش داده شد."
    prompt = (
        "به فارسی و فقط بر اساس داده‌های ورودی، یک جمع‌بندی ورزشی بی‌طرف بنویس. "
        "نکات قابل مشاهده، روند بازی و محدودیت داده را بگو. "
        "نتیجه قطعی، پیش‌بینی شرط‌بندی، سیگنال یا توصیه مالی نده. "
        "اگر داده کافی نیست صریح بگو.\n\n"
        f"داده مسابقه: {match_data}\nآمار: {stats_text}"
    )
    url=f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_API_KEY}"
    body={"contents":[{"parts":[{"text":prompt}]}]}
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            r=await client.post(url,json=body)
            r.raise_for_status()
            data=r.json()
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception:
        return "دریافت جمع‌بندی هوش مصنوعی ناموفق بود؛ اطلاعات آماری خام در دسترس است."
