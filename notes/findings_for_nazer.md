# یافته‌ها برای «🛡️ ناظر» — از چت «ایست بازرسی / واگن آخر ۱۰»
(شاخه‌ی claude/shelter5-film)

1. **داخل ماشین، قابل استفاده‌ی دوباره:** `blender/checkpoint/taxi_set.py` — هاچ‌بک سرمه‌ای از روی عکس‌های پژو ۲۰۸ (فرمون کوچیک، صفحه‌ی شناور، نوار نور آبی، در عقب لولادار، جاده‌ی کویر + ایست بازرسی). برای هر POV داخل ماشین.
2. **خم شدن طبیعی آدم ایستاده سمت پنجره:** چرخش rotation_euler.x کل اسکلت (حدود ۰٫۳ تا ۰٫۳۶ رادیان) موقع جلو اومدن — `blender/checkpoint/film.py` (مأمور). صورت نباید پشت سر مسافر قایم بشه.
3. **ضبط یک‌تکه‌ی کاربر → جمله‌های جدا:** faster-whisper، برش روی مرز جمله‌ها که به نزدیک‌ترین سکوت چسبونده می‌شه، بعد loudnorm I=-16 — نتیجه در `blender/checkpoint/vt_user/`.
4. **خطای av در faster-whisper:** صدا رو با ffmpeg به آرایه‌ی numpy بخون و آرایه رو بده، نه مسیر فایل.
5. **صدای فارسی ElevenLabs (اگه لازم شد):** eleven_v3 + language_code "fa" با creative_update_node و creative_run_flow_nodes؛ سکوت آخرش رو ببُر؛ بدون تغییر زیر و بمی.
6. **رندر مطمئن:** حداکثر ۲ رندر بلندر هم‌زمان (بیشتر = کمبود حافظه)؛ حلقه‌ی ری‌استارت `blender/checkpoint/local_chain.sh`؛ pack_all برای فایل workerها؛ workerها روی یک commit ثابت.
7. **Short → فیلم بلند:** تامبنیل با نوار زرد «ویدیوی کاملش توی کانال» در `blender/dance_long/out/thumb_day2/3_full_in_channel.jpg`؛ cliffhanger_end و prepend_hook در `blender/brand/brand.py`.
8. **رد شده توسط کاربر (استفاده نشه):** صدای رایگان فارسی Edge (Farid/Dilara) و Piper (amir/gyro/ganji) — کیفیت بد.
9. **vidIQ:** تغییر عنوان/Private یک‌بار لینک تأیید یوتیوب می‌خواد، هر تغییر ۵ اعتبار، و فهرستش گاهی از Studio عقب‌تره.

درباره‌ی صورت، پلک و لبخند از این چت چیز تازه‌ای نیست.
