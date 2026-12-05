"""Process the ElevenLabs takes of «واگن آخر ۶» into named, cleaned files + manifest.json.
raw/<key>.mp3  ->  S01_E06_SCnn_CHARACTERnn_nnn.mp3   (Lena: child pitch; Mom: helicopter loudspeaker)
    python3 voices.py"""
import json, os, subprocess
from captions import LINES
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..", "..", "PERSIAN_VOICE_SYSTEM", "AUDIO_OUTPUT", "LAST_WAGON", "S01_E06")
CHAR = {"me": "01", "me_t": "01", "mom_speaker": "08", "rahim": "09", "lena": "21"}
VOICE = {"01": ("Mard", "vJZ82xJdoy9JqX5RmoBD"), "08": ("NadiaFarsi", "G4jzGw3aUhKlAVnnIP7J"),
         "09": ("Wagon - Rahim", "41Jt86rYN2Yqnjt1W6hi"), "21": ("Amitis + child pitch 1.22", "C2wYIMnQQbFDm3qaosBN")}
SCENE = {"n1": 1, "lena1": 1, "rahim1": 1, "lena2": 1, "rahim2": 1, "n2": 2, "lena3": 2, "me1": 2, "n3": 2,
         "rahim3": 3, "mom1": 3, "lena4": 3, "me2": 3, "n4": 3}
FX = {"lena": "rubberband=pitch=1.22:formant=shifted:pitchq=quality,highpass=f=200,equalizer=f=3500:t=q:w=1.2:g=2",
      "mom_speaker": "highpass=f=420,lowpass=f=3600,acrusher=bits=11:mix=0.18,"
                     "aecho=0.8:0.55:180|420:0.3|0.18,volume=1.4"}
TRIM = "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse"


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


man, count = [], {}
for key, who, text, tag in LINES:
    c = CHAR[who]
    count[c] = count.get(c, 0) + 1
    name = f"S01_E06_SC{SCENE[key]:02d}_CHARACTER{c}_{count[c]:03d}.mp3"
    src, dst = os.path.join(BASE, "raw", key + ".mp3"), os.path.join(BASE, name)
    af = TRIM + ("," + FX[who] if who in FX else "")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", af, "-ar", "44100", "-b:a", "192k", dst], check=True)
    man.append(dict(key=key, file=name, speaker=who, character=c, voice=VOICE[c][0], voice_id=VOICE[c][1],
                    model="eleven_v4", text=text.replace("\n", " "), delivery=tag, duration=round(dur(dst), 3),
                    approved=c != "21"))
json.dump(man, open(os.path.join(BASE, "manifest.json"), "w"), ensure_ascii=False, indent=1)
print("\n".join(f"{m['key']:7s} {m['duration']:5.2f}  {m['file']}" for m in man))
