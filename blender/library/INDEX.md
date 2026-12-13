# Character library — every character we have made

Standing order from the user (2026-12-04): all characters are saved here so every film can reuse them.
One self-contained `.blend` per character (one collection `CHAR_<key>`: rig + body + clothes + hair + eyes),
rest pose, a preview `.png` next to it, and `_sheet.jpg` per group. Textures are linked from
`blender/cast/vendor` (recreated by `blender/cast/setup.sh` in every session).

```python
import sys; sys.path.insert(0, 'blender/library')
import load
objs = load.load('sheet/hero')          # appends collection CHAR_hero
```
Open by hand: `blender blender/library/characters/sheet/hero.blend`.
Rebuild one: `blender/cast/bpy.sh blender/library/build_one.py <system> <key> [zombie]`; all: `build_all.sh`;
then `python3 blender/library/make_index.py`.

Also part of the library (ready-made rigged files, not rebuilt here):
- `blender/ANIMATION_STUDIO/01_CHARACTER_LIBRARY/CHAR_001_ARIAN … CHAR_006_SHADOW/` — Model / Rig (Rigify) / Face /
  Materials / Animation_Library .blend per character (ARIAN, DANIEL, LINA, FATHER, MOTHER, SHADOW)
- `blender/BLENDER_ANIMATION/CHARACTERS/Main_Character.blend`, `Secondary_Character.blend`


## blocky — Blocky toy style (block body, rounded cube head; R15-style bone names, FBX in blender/blocky/out/)
Built by: blender/blocky/blocky.py

![blocky](characters/blocky/_sheet.jpg)

| file | name | size |
|---|---|---|
| `characters/blocky/hero.blend` | من (پسر پلیور آبی) — بلوکی | 0.1 MB |

## cartoon — Same cast, cartoon faces (the «دیوار» comic style)
Built by: cast.py with `cast.STYLE = cast.CARTOON`

![cartoon](characters/cartoon/_sheet.jpg)

| file | name | size |
|---|---|---|
| `characters/cartoon/anchor.blend` | گوینده اخبار | 3.4 MB |
| `characters/cartoon/arian.blend` | آرین | 3.6 MB |
| `characters/cartoon/kazemi.blend` | آقای کاظمی | 3.5 MB |
| `characters/cartoon/kian.blend` | کیان | 4.4 MB |
| `characters/cartoon/mahsa.blend` | مهسا | 4.9 MB |
| `characters/cartoon/me.blend` | من | 4.1 MB |
| `characters/cartoon/mom.blend` | مامان | 4.9 MB |
| `characters/cartoon/rezaei.blend` | آقای رضایی | 3.4 MB |
| `characters/cartoon/soldier.blend` | سرباز | 4.5 MB |

## charsys — New stylized character system (quality test: the blue-sweater boy)
Built by: blender/charsys/character.py

![charsys](characters/charsys/_sheet.jpg)

| file | name | size |
|---|---|---|
| `characters/charsys/hero.blend` | من (پسر پلیور آبی) | 4.6 MB |

## nila — «نیلا» stylized character study (with its studio scene and motion)
Built by: branch claude/nila-stylized-character, blender/nila/scene.py

![nila](characters/nila/_sheet.jpg)

| file | name | size |
|---|---|---|
| `characters/nila/nila.blend` | نیلا | 9.0 MB |

## hamzad — «همزاد» (puppets restyled after the user's reference pictures, 12 Dec 2026)
Built by: blender/blocky/hamzad/hamzad_cast.py (`build_one.py hamzad <key>`)

![hamzad](characters/hamzad/_sheet.jpg)

| file | name | size |
|---|---|---|
| `characters/hamzad/me.blend` | من (پسر، هودی نارنجی) | 4.1 MB |
| `characters/hamzad/mom.blend` | مامان (ژاکت سرخابی، موی جمع‌شده) | 3.3 MB |
| `characters/hamzad/hz.blend` | همزاد (کپی مامان، پوست خاکستری، ناخن سیاه) | 3.3 MB |

## puppets — Puppet cast
Built by: branch claude/great-newton-w2xf6z, blender/puppets/puppets.py

![puppets](characters/puppets/_sheet.jpg)

| file | name | size |
|---|---|---|
| `characters/puppets/anchor.blend` |  | 4.1 MB |
| `characters/puppets/arian.blend` |  | 4.6 MB |
| `characters/puppets/kazemi.blend` |  | 4.1 MB |
| `characters/puppets/kian.blend` |  | 3.6 MB |
| `characters/puppets/mahsa.blend` |  | 3.6 MB |
| `characters/puppets/me.blend` |  | 4.2 MB |
| `characters/puppets/mom.blend` |  | 3.6 MB |
| `characters/puppets/rezaei.blend` |  | 3.6 MB |

## realistic — Realistic permanent cast + film extras
Built by: blender/cast/cast.py  (`cast.spawn(key)`)

![realistic](characters/realistic/_sheet.jpg)

| file | name | size |
|---|---|---|
| `characters/realistic/anchor.blend` | گوینده اخبار | 3.3 MB |
| `characters/realistic/arian.blend` | آرین | 3.4 MB |
| `characters/realistic/arian_bus.blend` | آرین | 3.7 MB |
| `characters/realistic/child.blend` | بچه | 7.6 MB |
| `characters/realistic/cop.blend` | پلیس قلابی | 3.5 MB |
| `characters/realistic/driver.blend` | راننده | 3.3 MB |
| `characters/realistic/elder.blend` | پیر | 3.1 MB |
| `characters/realistic/firekeeper.blend` | آتش‌دار | 2.6 MB |
| `characters/realistic/hunter.blend` | شکارچی | 3.1 MB |
| `characters/realistic/kazemi.blend` | آقای کاظمی | 3.3 MB |
| `characters/realistic/kian.blend` | کیان | 4.2 MB |
| `characters/realistic/mahsa.blend` | مهسا | 4.7 MB |
| `characters/realistic/masked.blend` | نقاب‌دار | 3.9 MB |
| `characters/realistic/me.blend` | من | 3.9 MB |
| `characters/realistic/me_bus.blend` | من | 3.1 MB |
| `characters/realistic/mom.blend` | مامان | 4.7 MB |
| `characters/realistic/nina.blend` | نینا | 3.8 MB |
| `characters/realistic/nina_bus.blend` | نینا | 3.6 MB |
| `characters/realistic/rezaei.blend` | آقای رضایی | 3.2 MB |
| `characters/realistic/rezaei_zombie.blend` | آقای رضایی — زامبی | 3.1 MB |
| `characters/realistic/soldier.blend` | سرباز | 4.3 MB |
| `characters/realistic/teacher.blend` | معلم | 3.2 MB |

## sheet — The user's design sheet + the «اتوبوس شب» cast (Mahsa, driver, officer)
Built by: blender/night_bus/people.py

![sheet](characters/sheet/_sheet.jpg)

| file | name | size |
|---|---|---|
| `characters/sheet/driver.blend` | راننده اتوبوس | 4.5 MB |
| `characters/sheet/glasses.blend` | آرین (پسر عینکی) | 3.3 MB |
| `characters/sheet/hero.blend` | من (پسر پلیور آبی) | 3.5 MB |
| `characters/sheet/hero_zombie.blend` | من (پسر پلیور آبی) — زامبی | 3.5 MB |
| `characters/sheet/mahsa.blend` | مهسا («اتوبوس شب») | 4.5 MB |
| `characters/sheet/officer.blend` | مأمور قلابی (کلاه‌دار) | 4.0 MB |
| `characters/sheet/red.blend` | کیان (پسر پلیور قرمز) | 3.4 MB |
| `characters/sheet/teacher.blend` | آقای کاظمی (معلم) | 3.1 MB |

## soroush — The user himself (سروش)
Built by: blender/capture/me3d.py

![soroush](characters/soroush/_sheet.jpg)

| file | name | size |
|---|---|---|
| `characters/soroush/soroush.blend` | سروش | 3.3 MB |

## studio — Studio cartoon heads with a face rig
Built by: blender/studio/characters.py

![studio](characters/studio/_sheet.jpg)

| file | name | size |
|---|---|---|
| `characters/studio/arian.blend` | آرین | 4.7 MB |
| `characters/studio/kazemi.blend` | آقای کاظمی | 4.2 MB |
| `characters/studio/kian.blend` | کیان | 3.5 MB |
| `characters/studio/mom.blend` | مامان | 3.6 MB |
| `characters/studio/nina.blend` | نینا | 3.5 MB |

## toon — Toon puppets of the first cartoon films
Built by: blender/cast/toon_people.py

![toon](characters/toon/_sheet.jpg)

| file | name | size |
|---|---|---|
| `characters/toon/arian.blend` |  | 0.3 MB |
| `characters/toon/kazemi.blend` |  | 0.3 MB |
| `characters/toon/kian.blend` |  | 0.3 MB |
| `characters/toon/mahsa.blend` |  | 0.3 MB |
| `characters/toon/me.blend` |  | 0.3 MB |
| `characters/toon/mom.blend` |  | 0.3 MB |
| `characters/toon/rezaei.blend` |  | 0.3 MB |
| `characters/toon/soldier.blend` |  | 0.3 MB |

## zombie_center — THE ZOMBIE CENTER series cast
Built by: branch claude/great-newton-w2xf6z, blender/zombie_center/zc_cast.py

![zombie_center](characters/zombie_center/_sheet.jpg)

| file | name | size |
|---|---|---|
| `characters/zombie_center/zc_arin.blend` | آرین | 5.5 MB |
| `characters/zombie_center/zc_elena.blend` | دکتر النا | 3.5 MB |
| `characters/zombie_center/zc_mark.blend` | مارک | 4.5 MB |
| `characters/zombie_center/zc_nika.blend` | نیکا | 3.9 MB |
| `characters/zombie_center/zc_sam.blend` | سام | 3.4 MB |
| `characters/zombie_center/zc_sara.blend` | سارا | 3.8 MB |
