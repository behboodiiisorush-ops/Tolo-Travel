"""Fixed ElevenLabs voices of the «پهلوان‌ها» cast (designed 2026-12-02, picked by the user).
Workflow: the user records the lines himself; Claude converts each line with ElevenLabs Voice Changer
(speech-to-speech) into the character's voice. Claude does not generate the lines by text-to-speech."""
VOICES = {
    "bahram":   "Y1gC4HIc6DvXz6SviswQ",   # Pahlevan Bahram — deep, booming
    "jafar":    "Ezm3qHL9wu2A7vc2uFww",   # Pahlevan Jafar — high, nasal, quick
    "sadegh":   "ZxuBVfelzluCJnqq2gzq",   # Pahlevan Baba Sadegh — old, soft, shaky
    "shahrokh": "U3ZRrjv9fFTgSUZ2lSIU",   # Pahlevan Shahrokh — nasal, drawling, sly
}
