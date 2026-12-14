# «تهران؛ ساعت ۲۵» — Production Bible

Method (updated 2026-12-13): the user first chose no paid credits, then for the ep01 short **explicitly asked for ElevenLabs images (gpt-image-2.5-sunburst, 1 take) and ElevenLabs voices + SFX**. Voices: Nazanin = Aida (qGncbnqZ2F51o1JHj2RD), Sara = Sara (RBEKbcQ62sKk2tsmPsAU), Mahnaz = Hengameh (9HVxKdwDzPJv4huwQfAt), Amir = Bardia (HK9tza8tUQIeuBhqxjjw), Arman = Behdad (VRh7JKjRinXloWyY9m6H); eleven_v4, English v3 tags for delivery. Ask before spending again. Film: ep01/render.py (depth parallax + live effects). Original note:  **no paid credits at all — never generate images, voices or video with ElevenLabs/vidIQ for this series.** The user generates every image in their own image tool
from the prompts here. Voices are made by the user in ElevenLabs. Claude edits the film the same way as
`edits/kabul30_ep01/`: Ken Burns camera moves, crossfades, free effects (rain, phone glow, city sound), title cards.

- Format: 16:9, 1920×1080 (4K source images are fine), 24 fps, 6–8 minutes per episode.
- Language: natural spoken Tehrani Persian.
- Story: one continuous story; nothing resets between episodes. Episode 2 starts inside Arman's phone call.

## Project rules (from CLAUDE.md)
- Exception for this series (user): Mahnaz wears a loosely tied floral headscarf. Nazanin, Sara: no headscarf.
- **Exception for this series (user, 2026-12-13):** Tehran must be really Tehran — Milad Tower, Azadi, real street
  and metro signs (Sadeghiyeh…) and all Tehran landmarks are allowed and wanted.
- One full-frame image per shot (no collages). Phone messages, titles and captions are added by Claude in the edit.

## Style block (paste at the start of EVERY image prompt)
```
High-end cinematic 2D animation still, professional hand-drawn look, clean confident ink linework, painterly cel shading, detailed painted background, natural human proportions, expressive realistic faces, warm cinematic lighting, film composition, 16:9, no text, no watermark, no logo
```

## Tehran block (add to EVERY outdoor or window shot)
```
unmistakable contemporary Tehran atmosphere: dense mid-rise apartment blocks with beige brick and stone facades, small balconies with AC units, satellite dishes and laundry, narrow alleys with water channels (jube) under tall plane trees, tangled power lines, yellow and green taxis, motorbikes weaving through traffic, small corner shops and a sangak bakery with glowing oven, snow-capped Alborz mountains behind a light smog haze, pigeons on rooftops, Milad Tower on the skyline, real Tehran street and metro signs in Persian
```
Indoor Tehran details: Persian carpets, tea in small glasses on saucers, samovar, sugar cubes, wooden window frames,
pistachio/gaz on the table, geraniums on the windowsill, sounds of traffic and street sellers outside.

## Characters (fixed: never change these)
| Name | Age | Face and hair (always the same) | Main outfit |
|---|---|---|---|
| **NAZANIN** نازنین | 25 | oval face, soft jaw, dark brown almond eyes, thick softly arched eyebrows, small straight nose, full lips, **small beauty mark under her left eye**, **dark brown curly hair gathered in a loose messy bun with curly strands framing her face** (user's choice, look of the user's storyboard image), slim, 165 cm | black top, long camel trench coat, black scarf loosely around her neck, sunglasses pushed up on her head, dark navy jeans, white sneakers, black backpack |
| **SARA** سارا | 26 | round face, big lively hazel eyes, **voluminous curly black hair to the shoulders**, wide smile, slightly shorter than Nazanin | mustard oversized blazer, black turtleneck, wide black trousers, chunky silver hoop earrings |
| **AMIR** امیر | 28 | rectangular face, calm dark eyes, **short neat black hair, short trimmed black beard**, tall, broad shoulders | light grey shirt with sleeves rolled up, dark grey trousers, black leather watch |
| **ARMAN** آرمان | 27 | sharp cheekbones, intense dark eyes, **messy dark hair falling over his forehead, light stubble, thin scar through his right eyebrow**, lean | black hooded jacket, dark t-shirt, black cargo trousers, worn black boots |
| **MAHNAZ** مهناز | 50 | Nazanin's mother: warm round face, gentle brown eyes, **floral headscarf loosely tied over greying dark hair** (user's choice), laugh lines, slightly plump | floral headscarf, dusty-rose house dress, beige cardigan, reading glasses on a chain |

Relationships: Mahnaz is Nazanin's mother (they live alone together). Sara is Nazanin's best friend and coworker.
Amir is a coworker, quietly fond of Nazanin. Arman is Nazanin's former love; he disappeared three years ago without a word.

## Environments
| Code | Place | Fixed look |
|---|---|---|
| E1 | Nazanin's flat (Sadeghiyeh): bedroom | small room, window with white sheer curtain facing an apartment block, wooden desk with laptop and plants, bed with grey-blue duvet, fairy lights, bookshelf |
| E2 | Kitchen | narrow kitchen, cream cabinets, samovar and teapot, small table with two chairs, window with morning light, potted geranium |
| E3 | Tehran streets | dense traffic, yellow-green taxis (no signs), plane trees, tangled power lines, Alborz mountains in the haze |
| E4 | Metro | crowded carriage, steel poles, blue seats, people with phones |
| E5 | Ad agency office | open-plan, big windows over the city, mood boards with abstract designs (no words), monstera plants |
| E6 | Café | small café, warm wood, exposed brick, Edison bulbs, big window onto a rainy street |
| E7 | Night street in the rain | wet asphalt reflecting neon colours (no readable signs), umbrellas, car lights |

## Story so far
- **Ep1 «ساعت ۷:۳۰»** (in production): Nazanin wakes at 7:30 → landlord message → kitchen talk with Mahnaz →
  busy Tehran streets → work → meets Sara and Amir → café talk about Arman → unexpected call from Arman at the end
  of the day: he is back in Tehran and reveals a truth from three years ago. Cliffhanger.

## Image status
| Step | Status |
|---|---|
| Nazanin turnaround / expressions / poses | prompts in `SHEETS.md`, waiting for the user's images. Test image: `ep01/img/shot03_test.png` (approved look, curly hair) |
| Sara, Amir, Arman, Mahnaz sheets | — |
| E1, E2 environment sheets | — |
| Ep1 script + shot list | done: `ep01/EP01.md` (34 shots), waiting for images and voices |

## سبک Short روایی (از قسمت ۱ نسخه‌ی عمودی، به درخواست کاربر)
- عمودی 1080x1920، حدود ۳ دقیقه، مثل مرجع https://youtube.com/shorts/gWA5NZzwy5Q
- **فقط یک راوی، دختر پرانرژی** (کاربر خواست؛ صدای جدا برای شخصیت‌ها نمی‌خواهیم): ElevenLabs «Rashnow - Confident & Dynamic» `g36FEKq8A536osj4GuaD`، eleven_v4 با تگ‌های [excited]، [whispers]، [shocked] و …. دیالوگ‌ها را هم خود راوی نقل می‌کند. متن‌ها: `ep01/audio/girl/script.json`.
- روایت با عکس‌ها هماهنگ: هر جمله روی عکس خودش، برش‌ها روی زمان کلمه‌ها (words.json).
- قلاب (hook) در ۳ ثانیه‌ی اول، زیرنویس کلمه‌به‌کلمه با هایلایت زرد، نشان ساعت بالا-راست که در طول روز جلو می‌رود.
- **موشن‌گرافیک روی عکس‌ها** (کاربر خواست): آلارم، نوتیفیکیشن پیام، مهر «مهلت: امروز!»، برچسب اسم شخصیت‌ها، نقشه‌ی مسیر، خط مترو، «بوق!/ویژ!»، اسم آرمان با گلیچ، صفحه‌ی تماس ناشناس.
- **پایان تعاملی**: سوال با چند گزینه (قسمت ۱: «نازنین چیکار کنه؟» ۱. بیخیال بشه و بگه برام مهم نیست ۲. بره پیش آرمان ببینه داستان چیه ۳. آرمانو بلاک کنه — متن خود کاربر)، و «جوابتونو کامنت کنید». سریال تعاملی است؛ جایگزین قانون «یک سوال» CLAUDE.md.
- رندر: `ep01/render_short.py`.

## انتشار (عنوان، توضیحات، هشتگ) — قسمت ۱
- عنوان: «بعد از ۳ سال زنگ زد… «من خودم نرفتم» 😳 | تهران؛ ساعت ۲۵ قسمت ۱ #shorts»
- هشتگ‌ها (حداکثر ۱۵، سه‌تای اول: #shorts #داستان #سریال): #shorts #داستان #سریال #داستان_فارسی #تهران #سریال_ایرانی #عاشقانه #داستان_کوتاه #انیمیشن #تعاملی #persian #iran #tehran #storytime
- توضیحات: خلاصه‌ی قلاب + سوال سه‌گزینه‌ای + «جوابتونو کامنت کنید»؛ کامنت اول را خود کاربر پین کند.
- ریلز/تیک‌تاک: همان متن، #shorts → #reels / #fyp. کاور: `ep01/out/tehran25_ep01_cover.jpg` (`thumb.py`).

## استاندارد AGETOBUDI STUDIO (از ۲۰۲۶-۱۲-۱۴، برای ویدیوهای بعدی)
- امضای ثابت `AN ORIGINAL PRODUCTION BY AGETOBUDI STUDIO` در خروجی نهایی هر ویدیوی جدید: کوچک، گوشه، هم‌رنگ صحنه، یکسان در همه‌ی قسمت‌ها، روی صورت/زیرنویس نیاید.
- بعد از هر ویدیو یک پرونده: عنوان، تاریخ و قسمت، سریال، داستان، فیلم‌نامه و دیالوگ، شخصیت‌ها، تصاویر مرجع، محیط‌ها، نرم‌افزارها، پرامپت‌های مهم، دوربین/نور/انیمیشن، صدا، تدوین و نسخه‌ها، سورس و خروجی، انتشار. کمبود = «نامشخص»؛ چیزی حدس زده نشود.
- هر شخصیت/محیط/وسیله/انیمیشن یک شناسه‌ی یکتا؛ استفاده‌ی دوباره = ارجاع، نه کپی.
- داستان هر قسمت مستقل؛ سورس و خروجی آرشیو شود.
