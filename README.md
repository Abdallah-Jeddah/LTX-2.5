# LTX-2.5 AI Studio

واجهة ويب عربية (RTL) لإعداد طلبات توليد الفيديو والصوت باستخدام LTX-2.5.

> **تنبيه:** هذا المستودع يجهّز واجهة التحكم وخدمة API الوسيطة فقط. لا يحتوي أوزان النموذج ولا يشغّل الاستدلال على GitHub أو Render Free. يلزم خادم GPU لتشغيل LTX-2.5، ثم ربطه بالواجهة عبر متغير البيئة `LTX_API_URL`.

## المزايا
- توليد فيديو من وصف نصي (Text-to-Video).
- تحويل صورة إلى فيديو (Image-to-Video).
- إعداد مدة المقطع، الدقة، ونسبة العرض.
- خيار طلب صوت متزامن.
- واجهة عربية متجاوبة مع الجوال.

## البنية
- `public/index.html`: الواجهة العربية.
- `app.py`: خادم FastAPI، وفحص الحالة، وتمرير طلبات التوليد إلى خادم الاستدلال.
- خادم LTX GPU: يشغّل مستودع Lightricks الرسمي ويقدم واجهة HTTP متوافقة موضحة أدناه.

## التشغيل المحلي للواجهة

يتطلب Python 3.11 أو أحدث:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
```

افتح `http://localhost:8000`.

على Windows استخدم:
```powershell
.venv\Scripts\activate
```

## ربط خادم توليد LTX

اضبط متغير البيئة `LTX_API_URL` ليشير إلى عنوان خادم الاستدلال، مثال:
```bash
export LTX_API_URL="http://GPU-SERVER:8001"
```

تقوم الواجهة بإرسال `POST /generate` إلى هذا العنوان باستخدام multipart/form-data:
- `prompt`: وصف المشهد.
- `duration`: المدة بالثواني.
- `resolution`: الدقة (720p أو 1080p).
- `aspect_ratio`: النسبة (16:9 أو 9:16 أو 1:1).
- `generate_audio`: true أو false.
- `image`: ملف صورة اختياري.

يجب أن يعيد خادم GPU استجابة JSON تحتوي على رابط فيديو في الحقل `video_url`، أو تفاصيل مهمة في الحقل `message`. هذا العقد هو واجهة الربط الخاصة بهذا المشروع، وليس واجهة رسمية صادرة عن Lightricks.

## تثبيت محرك LTX-2.5 الرسمي على خادم GPU

المصدر الرسمي: https://github.com/Lightricks/LTX-2

```bash
git clone https://github.com/Lightricks/LTX-2.git
cd LTX-2
uv sync --extra natten
hf auth login
hf download Lightricks/LTX-2.5 \
  diffusion_models/ltx-2.5-22b-distilled-transformer-bf16.safetensors \
  text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors \
  vae/ltx-2.5-video-vae-bf16.safetensors \
  vae/ltx-2.5-audio-vae-bf16.safetensors \
  latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors \
  --local-dir models/ltx-2.5
```

حجم الملفات المذكورة يقارب 66 GiB. قد يتطلب تنزيلها تسجيل الدخول إلى Hugging Face وقبول شروط النموذج. راجع بطاقة النموذج والترخيص قبل الاستخدام.

## النشر

يمكن تشغيل الواجهة على خادم يدعم Python/Docker. لا تستخدم استضافة واجهات مجانية محدودة الموارد لتشغيل النموذج نفسه؛ افصل واجهة الويب عن خادم GPU.

## الترخيص

كود LTX-2 الرسمي منشور بترخيص Apache 2.0، بينما أوزان LTX-2.5 تخضع لترخيص LTX-2.x Community License منفصل. راجع الشروط الرسمية قبل الاستخدام التجاري.
