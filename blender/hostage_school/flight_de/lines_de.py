"""«Flug ohne Wiederkehr» — the German version of «پرواز بی‌بازگشت» (blender/hostage_school/flight on branch
claude/stick-figure-jo3vsw). Same picture and timing; German voices (ElevenLabs eleven_v4, native German), German
captions, German title and question. Each German line sits in the slot of its Persian line (timing.json there)."""
TITLE = "Flug ohne Wiederkehr"
SERIES = "Die Geiselschule"
QUESTION_TEXT = "Wärst du an Arians Stelle eingeschritten?"
NAMES = {"arian": "Arian", "daniel": "Daniel", "sara": "Sara", "teacher": "Der Lehrer", "s4": "Behrad",
         "kaveh": "Kaveh", "bardia": "Bardia", "captain": "Pilot (Lautsprecher)", "attendant": "Flugbegleiterin"}
VOICE = {   # native German voices (ElevenLabs library)
    "arian": "KJGvwDt0zADAAvDmMQEN",      # Leon – Friendly German Creator
    "daniel": "77zvir9P2rCWN6psoCbE",     # Luca – Funny & Warm
    "s4": "smjqSjPUAZGM7nWgNEHZ",         # Kevin – Young & Optimistic
    "sara": "Hd5gIq4mVkoFXV4qmsRZ",       # Lotte – Cheeky and Spirited
    "teacher": "rE9Do9cqtRVOXi2fNKRD",    # Jonas – calm, deep
    "kaveh": "Fftx7E5hQ0N8c7dfdNpd",      # Erik Johannsen – young, bright
    "bardia": "JuAR5aASfomx0YTiNRiF",     # Alexandro – young, powerful
    "captain": "eXhTUjcG8xueVRISdiBv",    # Tobias – bold, polished
    "attendant": "zvyy63RNSf5TkjmNRMDJ",  # Hannah – warm, lively
}
# fn -> (German text, ElevenLabs v4 tags). fn and speaker come from lines_f.py of the Persian film.
DE = {
    "01_captain_welcome": ("Liebe Fluggäste, willkommen an Bord unseres Fluges von Maschhad nach Teheran. Die Flugzeit beträgt etwa eine Stunde und zehn Minuten.", "[calm, professional, airplane announcement]"),
    "02_daniel_sandwich": ("Eine Stunde zehn? Bis Teheran schaff ich zwei Sandwiches.", "[joking, cheerful]"),
    "03_sara_hungry": ("Du hast immer Hunger, Daniel.", "[laughs softly, teasing]"),
    "04_att_tea": ("Tee, Kaffee, Saft?", "[friendly, polite]"),
    "05_daniel_two": ("Zwei Sandwiches, bitte!", "[cheerful]"),
    "06_kaveh_sure": ("Bardia... bist du sicher? Ich hab Angst.", "[whispers, nervous]"),
    "07_bardia_ny": ("Psst! Wenn das Anschnallzeichen ausgeht. New York, vergiss das nicht.", "[whispers, tense]"),
    "08_arian_knife": ("Daniel... der Typ da hat ein Messer im Ärmel.", "[whispers, alarmed]"),
    "09_daniel_dream": ("Ein Messer? Im Flugzeug? Du hast geträumt.", "[whispers, doubtful]"),
    "10_bardia_nomove": ("Keiner bewegt sich! Alle bleiben sitzen!", "[shouting, aggressive]"),
    "11_att_please": ("Bitte... beruhig dich... alles, was du willst!", "[terrified, crying]"),
    "12_bardia_door": ("Mach die Cockpittür auf. Sofort!", "[shouting, threatening]"),
    "13_kaveh_shake": ("Bardia... meine Hand zittert...", "[scared, shaky]"),
    "14_bardia_go": ("Kaveh, ruhig! Geh nach vorne!", "[angry, hissing]"),
    "15_captain_ny": ("Liebe Fluggäste... bitte bewahren Sie Ruhe. Auf Verlangen dieser zwei Männer... fliegen wir jetzt nach New York.", "[tense, shaky, airplane announcement]"),
    "16_sara_ny": ("New York?! Mit diesem Flugzeug?", "[shocked, scared]"),
    "17_teacher_down": ("Kinder, Köpfe runter. Macht gar nichts.", "[whispers, firm]"),
    "18_teacher_fuel": ("Hören Sie! Der Sprit reicht nur für einen kurzen Flug. Bis New York schafft es das nie!", "[loud, urgent]"),
    "19_bardia_sit": ("Setz dich hin! Wir haben alles berechnet!", "[shouting, angry]"),
    "20_kaveh_dubai": ("Bardia... der Pilot sagt, der Sprit reicht nur bis Teheran... vielleicht knapp bis Dubai!", "[panicked, fast]"),
    "21_bardia_dubai": ("Dubai?! Wir haben New York gesagt! Sag ihm, er soll fliegen!", "[furious, shouting, fast]"),
    "22_kaveh_youSaid": ("Du hast gesagt, der Sprit reicht! Du hast gesagt, alles ist bereit!", "[shouting, crying, fast]"),
    "23_bardia_shut": ("Halt die Klappe, Kaveh!", "[screaming]"),
    "24_behrad_now": ("Jetzt! Packt ihn!", "[shouting, brave]"),
    "25_sara_knife": ("Arian! Das Messer! Unter deinem Fuß!", "[screaming]"),
    "26_kaveh_give": ("Gib's mir! Gib's mir, Kleiner!", "[shouting, desperate]"),
    "27_arian_no": ("Nein! Komm nicht näher!", "[shouting, scared but firm]"),
    "28_daniel_grab": ("Herr Lehrer! Halten Sie ihn!", "[shouting]"),
    "29_captain_empty": ("Der Treibstoff ist alle! Die Triebwerke gehen aus! Alle anschnallen!", "[shouting, urgent, airplane announcement]"),
    "30_kaveh_sorry": ("Wir wollten doch nur weg... wir wollten nicht, dass es so endet...", "[crying, broken]"),
    "31_daniel_island": ("Arian... schau... da unten... eine Insel!", "[scared, pointing]"),
    "32_arian_map": ("Diese Inseln... sind auf keiner Karte...", "[whispers, stunned]"),
    "33_captain_brace": ("Bereit zur Notlandung! Köpfe runter! Köpfe runter!", "[shouting, airplane announcement]"),
}
