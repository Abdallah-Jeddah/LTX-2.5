import os
from pathlib import Path
from typing import Optional

import httpx
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

BASE_DIR = Path(__file__).resolve().parent
PUBLIC_DIR = BASE_DIR / "public"
MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "20"))
LTX_API_URL = os.getenv("LTX_API_URL", "").rstrip("/")

app = FastAPI(title="LTX-2.5 AI Studio", version="1.0.0")
app.mount("/static", StaticFiles(directory=PUBLIC_DIR), name="static")


@app.get("/")
async def home():
    return FileResponse(PUBLIC_DIR / "index.html")


@app.get("/api/health")
async def health():
    # لا نعرض أي أسرار أو مفاتيح اتصال للمتصفح.
    return {
        "status": "ok",
        "inference_configured": bool(LTX_API_URL),
        "message": "واجهة التحكم تعمل" if LTX_API_URL else "واجهة التحكم تعمل، لكن خادم GPU غير مربوط بعد",
    }


@app.post("/api/generate")
async def generate(
    prompt: str = Form(...),
    duration: int = Form(5),
    resolution: str = Form("720p"),
    aspect_ratio: str = Form("9:16"),
    generate_audio: bool = Form(True),
    image: Optional[UploadFile] = File(None),
):
    prompt = prompt.strip()
    if not prompt:
        raise HTTPException(status_code=400, detail="اكتب وصف الفيديو أولاً")
    if len(prompt) > 5000:
        raise HTTPException(status_code=400, detail="الوصف طويل جداً")
    if duration not in (5, 10, 15):
        raise HTTPException(status_code=400, detail="المدة غير مدعومة")
    if resolution not in ("720p", "1080p"):
        raise HTTPException(status_code=400, detail="الدقة غير مدعومة")
    if aspect_ratio not in ("9:16", "16:9", "1:1"):
        raise HTTPException(status_code=400, detail="نسبة العرض غير مدعومة")

    image_bytes = None
    image_name = None
    image_type = None
    if image and image.filename:
        image_bytes = await image.read()
        if len(image_bytes) > MAX_UPLOAD_MB * 1024 * 1024:
            raise HTTPException(status_code=413, detail=f"حجم الصورة يتجاوز {MAX_UPLOAD_MB} MB")
        if image.content_type not in ("image/jpeg", "image/png", "image/webp"):
            raise HTTPException(status_code=415, detail="استخدم صورة JPG أو PNG أو WEBP")
        image_name = Path(image.filename).name
        image_type = image.content_type

    if not LTX_API_URL:
        raise HTTPException(
            status_code=503,
            detail="لم يتم ربط خادم GPU بعد. أضف LTX_API_URL بعد تجهيز خادم الاستدلال.",
        )

    data = {
        "prompt": prompt,
        "duration": str(duration),
        "resolution": resolution,
        "aspect_ratio": aspect_ratio,
        "generate_audio": str(generate_audio).lower(),
    }
    files = {"image": (image_name, image_bytes, image_type)} if image_bytes else None

    try:
        async with httpx.AsyncClient(timeout=1800.0) as client:
            response = await client.post(
                f"{LTX_API_URL}/generate",
                data=data,
                files=files,
            )
            response.raise_for_status()
            result = response.json()
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail=f"خادم التوليد أعاد خطأ: {exc.response.status_code}") from exc
    except (httpx.RequestError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="تعذر الاتصال بخادم التوليد أو كانت استجابته غير صالحة") from exc

    if not isinstance(result, dict):
        raise HTTPException(status_code=502, detail="استجابة خادم التوليد غير صحيحة")
    return result
