"""One fixed ElevenLabs voice per character (the series' voices from «پناهگاه ۳» + two new ones), eleven_multilingual_v2.
Takes in el_voice/<key>.mp3 (flow EELJG1oateWxPDF3yAzO, see sessions.txt)."""
VOICES = {   # voice_id from creative_list_voices
    "Me": ("Aramofen", "QMSZ0tTD0GwA4wrqCGak"),
    "Mom": ("Hengameh - Warm, Expressive, Storyteller", "9HVxKdwDzPJv4huwQfAt"),
    "Lena": ("Amitis - Young & Soft", "C2wYIMnQQbFDm3qaosBN"),          # +3 st, formants kept
    "Rescuer": ("Najib - Cinematic Global", "kPvNckaRrVKKOdG48z3b"),
    "Old man": ("Mard - Narrator, Actor, Storyteller", "vJZ82xJdoy9JqX5RmoBD"),
    "Stranger 1": ("MohammadHossein - Old Money Narrator", "qIzr1Kq6CyeYNQkLnWy4"),   # new in ep 5: calm, cold
    "Speaker": ("Kasra - Warm, Clear Persian Narrator", "A61IUh0giTaWzZ84XQwV"),     # new in ep 5: the loudspeaker
}
