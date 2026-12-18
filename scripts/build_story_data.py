import json, re, os

ROOT = r'C:\Users\고보민\.gemini\antigravity\scratch\orpheus-reader'
MD_PATH = os.path.join(ROOT, 'orpheus.md')
CHARS_PATH = os.path.join(ROOT, 'data', 'characters.json')
BGS_PATH = os.path.join(ROOT, 'data', 'backgrounds.json')

with open(CHARS_PATH, encoding='utf-8') as f:
    CHARS_DATA = json.load(f)
with open(BGS_PATH, encoding='utf-8') as f:
    BGS_DATA = json.load(f)

CHAR_MAP = {c['id']: c for c in CHARS_DATA['characters']}
BG_MAP = {b['id']: b for b in BGS_DATA['backgrounds']}

# Cinematic shot palette to guarantee visual variety & zero consecutive repeats
SHOT_PRESETS = [
    ("EWS (Extreme Wide Shot)", "sweeping high-angle establishing vista, 24mm anamorphic lens, deep atmospheric perspective"),
    ("WS (Wide Shot)", "rule-of-thirds composition with natural foreground framing (branches, stone arches, or columns), 35mm lens"),
    ("MS (Medium Shot)", "dynamic three-quarter angle, natural shallow depth of field, 50mm Kodak Portra lens"),
    ("MCU (Medium Close-Up)", "intimate eye-level framing capturing subtle facial emotion and hand gesture, 85mm prime lens"),
    ("CU (Close-Up)", "tight emotional portrait with soft rim lighting and bokeh background, 85mm lens"),
    ("ECU (Extreme Close-Up)", "macro detail focus on hands, golden lyre strings, eyes, flowers, or footsteps, 100mm macro lens"),
    ("Low Angle Hero Shot", "dramatic low-angle upward perspective emphasizing grandeur and courage, 28mm wide lens"),
    ("OTS (Over-the-Shoulder)", "cinematic over-the-shoulder perspective creating tension and spatial depth, 50mm lens"),
    ("High Angle Shot", "elevated downward camera angle revealing scale and vulnerability, 35mm lens"),
    ("Backlit Silhouette", "dramatic golden or silver rim-lit silhouette against glowing background light, 50mm lens"),
]

def smart_split_sentence(text):
    """Split a long sentence into 2 cinematic beats if it has >=12 words and a natural clause boundary."""
    words = text.split()
    if len(words) < 12:
        return [text]
    # Try natural clause split points near the middle
    patterns = [
        r'(,\s+(?:and|but|yet|so|because|as|while|then|before|until|who|where)\s+)',
        r'(;\s+)',
        r'(\.\s+["\']?[A-Z])',
        r'(,\s+)',
        r'(\s+(?:and|but|because|as|while|before|until)\s+)',
    ]
    mid = len(text) / 2
    for pat in patterns:
        matches = list(re.finditer(pat, text))
        best = None
        best_dist = 1e9
        for m in matches:
            pos = m.start()
            # Keep both halves meaningful (at least 4 words each)
            left = text[:m.end()].strip() if pat.startswith(r'(,') or pat.startswith(r'(;') else text[:m.start()].strip()
            right = text[m.end():].strip() if pat.startswith(r'(,') or pat.startswith(r'(;') else text[m.start():].strip()
            if pat == r'(\.\s+["\']?[A-Z])':
                left = text[:m.start()+1].strip()
                right = text[m.start()+1:].strip()
            if len(left.split()) >= 4 and len(right.split()) >= 4:
                dist = abs(pos - mid)
                if dist < best_dist:
                    best_dist = dist
                    best = (left, right)
        if best:
            return [best[0], best[1]]
    return [text]

def detect_characters(text, ch_num):
    t = text.lower()
    found = []
    if any(k in t for k in ['orpheus', 'boy', 'his ', 'he ', 'him ', 'himself', 'lyre', 'musician']):
        found.append('orpheus')
    if any(k in t for k in ['eurydice', 'nymph', 'she ', 'her ', 'bride', 'wedding', 'marry']):
        found.append('eurydice')
    if 'apollo' in t:
        found.append('apollo')
    if 'calliope' in t or 'mother' in t or 'muse' in t:
        found.append('calliope')
    if 'jason' in t or 'argonaut' in t:
        found.append('jason')
    if 'charon' in t or 'boatman' in t:
        found.append('charon')
    if 'cerberus' in t or 'three-headed' in t or 'three heads' in t or 'sleeping dog' in t or 'huge head' in t:
        found.append('cerberus')
    if 'hades' in t or 'king' in t:
        if ch_num in (8, 9):
            found.append('hades')
    if 'persephone' in t or 'queen' in t:
        found.append('persephone')
    if not found and ch_num <= 10:
        found.append('orpheus')
    return found

def detect_background(text, ch_num):
    t = text.lower()
    if ch_num == 3 or any(k in t for k in ['argo', 'ship', 'sailor', 'siren', 'oar', 'deck', 'wave']):
        return 'argo_sea'
    if ch_num == 5 or (ch_num == 4 and any(k in t for k in ['meadow', 'wedding', 'flower', 'grass', 'snake'])):
        return 'wedding_meadow'
    if ch_num == 6 or (ch_num in (9, 10) and any(k in t for k in ['cave', 'stair', 'tunnel', 'path', 'sunlight', 'mouth', 'mist', 'climb', 'step'])):
        return 'cave_descent'
    if ch_num == 7 or any(k in t for k in ['styx', 'charon', 'boat', 'cerberus', 'gate']):
        return 'river_styx'
    if ch_num == 8 or (ch_num == 9 and any(k in t for k in ['hades', 'persephone', 'rule', 'hand', 'promise', 'hall'])):
        return 'hades_hall'
    return 'thrace_woods'

def pick_cinematic_shot(text, idx, prev_shot_idx, is_opening):
    t = text.lower()
    preferred = None
    if is_opening:
        preferred = 0  # EWS establishing shot
    elif any(k in t for k in ['string', 'finger', 'heel', 'snake', 'tear', 'hand', 'feet', 'paw', 'crown', 'flower', 'lyre', 'eye']):
        preferred = 5  # ECU
    elif any(k in t for k in ['giant', 'towering', 'mighty', 'booming', 'jumped onto', 'king', 'tall']):
        preferred = 6  # Low Angle Hero Shot
    elif any(k in t for k in ['look back', 'behind', 'turned around', 'over the side', 'walked away', 'following']):
        preferred = 7  # OTS
    elif any(k in t for k in ['sunlight', 'cave', 'dark', 'shadow', 'fog', 'mist', 'stars', 'night sky', 'moonlight']):
        preferred = 9  # Backlit Silhouette
    elif any(k in t for k in ['down', 'stairs', 'river', 'meadow', 'forest', 'woods', 'mountain']):
        preferred = 8  # High Angle
    elif any(k in t for k in ['smiled', 'whispered', 'gasped', 'cried', 'sad', 'scared', 'love', 'softly']):
        preferred = 4  # CU
    if preferred is None or preferred == prev_shot_idx:
        # deterministic varied rotation avoiding prev_shot_idx
        candidates = [i for i in range(len(SHOT_PRESETS)) if i != prev_shot_idx]
        preferred = candidates[(idx * 3 + 1) % len(candidates)]
    return preferred

# Parse orpheus.md
with open(MD_PATH, encoding='utf-8') as f:
    raw_lines = [l.strip() for l in f if l.strip()]

title = "Orpheus and the Golden Lyre"
subtitle = "Trust the Way, Keep Your Promise, and Share a Kind Heart"
chapters = []
cur_ch = None

for line in raw_lines:
    if line.startswith('# '):
        title = line[2:].strip()
    elif line.startswith('Subtitle:'):
        subtitle = line.split(':', 1)[1].strip()
    elif line.startswith('## '):
        ch_title = line[3:].strip()
        cur_ch = {"num": len(chapters) + 1, "title": ch_title, "lines": []}
        chapters.append(cur_ch)
    elif cur_ch is not None:
        cur_ch["lines"].append(line)

# Build scenes & book_data
scenes_by_page = {}
all_scenes = []
book_pages = []
poems_toc = []

scene_counter = 0
sentence_counter = 0
prev_shot = -1

for ch in chapters:
    pnum = ch["num"]
    pstr = str(pnum)
    scenes_by_page[pstr] = []
    poems_toc.append({
        "title": ch["title"],
        "start_page": pnum,
        "end_page": pnum,
        "page_count": 1
    })

    stanzas = [[{"plain": ch["title"], "html": ch["title"], "indent": 0, "is_opening": True}]]
    for raw_sent in ch["lines"]:
        stanzas.append([{"plain": raw_sent, "html": raw_sent, "indent": 0, "is_opening": False}])

    book_pages.append({
        "pdf_page": pnum,
        "printed_page": pnum,
        "section_title": ch["title"],
        "stanzas": stanzas,
        "notes": []
    })

    # Scene 1 of chapter: Chapter Opening Title + First Beat (or standalone opening if first sentence splits)
    for l_idx, raw_sent in enumerate(ch["lines"]):
        sentence_counter += 1
        sent_id = f"ch{pnum:02d}_s{l_idx+1:02d}"
        beats = smart_split_sentence(raw_sent)

        for b_idx, beat_text in enumerate(beats):
            scene_counter += 1
            sid = f"s{scene_counter:03d}"
            is_open = (l_idx == 0 and b_idx == 0)

            scene_lines = []
            if is_open:
                scene_lines.append({
                    "plain": ch["title"],
                    "html": ch["title"],
                    "indent": 0,
                    "is_opening": True
                })
            scene_lines.append({
                "plain": beat_text,
                "html": beat_text,
                "indent": 0,
                "is_opening": False
            })

            chars = detect_characters(raw_sent, pnum)
            bg_id = detect_background(raw_sent, pnum)
            shot_idx = pick_cinematic_shot(beat_text, scene_counter, prev_shot, is_open)
            prev_shot = shot_idx
            shot_name, shot_desc = SHOT_PRESETS[shot_idx]

            # Build height relationship note if 2+ characters
            height_note = ""
            if len(chars) >= 2:
                parts = [f"{CHAR_MAP[c]['name']} ({CHAR_MAP[c]['height_cm']}cm)" for c in chars if c in CHAR_MAP]
                height_note = "Relative heights: " + ", ".join(parts) + "."

            char_tokens = " ".join(CHAR_MAP[c]['prompt_token'] + "." for c in chars if c in CHAR_MAP)
            bg_token = BG_MAP[bg_id]['prompt_token']

            scene_prompt = (
                f"{shot_name}, {shot_desc}. "
                f"Scene action: {beat_text} "
                f"{char_tokens} {height_note} "
                f"Setting: {bg_token}. "
                f"Photorealistic 35mm Kodak Portra film still, authentic ancient Greek live-action cinema photography, natural lighting, no text, no watermarks."
            ).strip()

            scene_obj = {
                "scene_id": sid,
                "page": pnum,
                "sentence_id": sent_id,
                "beat_index": b_idx + 1,
                "beat_total": len(beats),
                "is_stanza_start": (b_idx == 0),
                "is_stanza_end": (b_idx == len(beats) - 1),
                "image_path": f"illustrations/{sid}.png",
                "shot_type": shot_name,
                "characters": chars,
                "background": bg_id,
                "lines": scene_lines
            }
            scenes_by_page[pstr].append(scene_obj)
            all_scenes.append({
                "scene_id": sid,
                "page": pnum,
                "sentence_id": sent_id,
                "beat_text": beat_text,
                "full_sentence": raw_sent,
                "shot_type": shot_name,
                "characters": chars,
                "background": bg_id,
                "prompt": scene_prompt
            })

# Write data/book_data.js
book_data = {
    "title": title,
    "subtitle": subtitle,
    "reading_level": "Lexile 250L / AR 2.0",
    "language": "American English (New York)",
    "source_file": "orpheus.md",
    "total_pages": len(book_pages),
    "printed_page_range": [1, len(book_pages)],
    "swapped_scans_corrected": [],
    "poems": poems_toc,
    "pages": book_pages
}

with open(os.path.join(ROOT, 'data', 'book_data.js'), 'w', encoding='utf-8') as f:
    f.write("window.BOOK_DATA = " + json.dumps(book_data, ensure_ascii=False, indent=2) + ";\n")

with open(os.path.join(ROOT, 'data', 'scenes_data.js'), 'w', encoding='utf-8') as f:
    f.write("window.SCENES_BY_PAGE = " + json.dumps(scenes_by_page, ensure_ascii=False, indent=2) + ";\n")

with open(os.path.join(ROOT, 'data', 'scenes.json'), 'w', encoding='utf-8') as f:
    json.dump({"total_scenes": len(all_scenes), "total_sheets_2x2": (len(all_scenes) + 3) // 4, "scenes": all_scenes}, f, ensure_ascii=False, indent=2)

# Empty manifest initially (populated as images are generated)
with open(os.path.join(ROOT, 'data', 'illustrations_manifest.js'), 'w', encoding='utf-8') as f:
    f.write("window.GENERATED_SCENES = {};\n")

# Build rich vocabulary dictionary (AR 2.0 / Lexile 250L friendly)
VOCAB_ENTRIES = [
    ("orpheus", "Orpheus", "n.", "PN", "OR-fee-us", "오르페우스", "A gentle Greek hero who played the sweetest music in the world.", True),
    ("eurydice", "Eurydice", "n.", "PN", "yoo-RID-ih-see", "에우리디케", "A kind wood nymph who married Orpheus.", True),
    ("thrace", "Thrace", "n.", "PN", "thrays", "트라키아", "A green ancient land in northern Greece.", True),
    ("calliope", "Calliope", "n.", "PN", "kuh-LY-uh-pee", "칼리오페", "Orpheus's mother, the Muse of poetry and song.", True),
    ("apollo", "Apollo", "n.", "PN", "uh-PAH-loh", "아폴론", "The Greek god of music, sun, and light.", True),
    ("jason", "Jason", "n.", "PN", "JAY-sun", "이아손", "The brave captain of the ship Argo.", True),
    ("argonauts", "Argonauts", "n.", "PN", "AR-guh-nawts", "아르고호 선원들", "The brave heroes who sailed with Jason on the Argo.", True),
    ("argo", "Argo", "n.", "PN", "AR-goh", "아르고호", "The great wooden ship sailed by Jason and his friends.", True),
    ("sirens", "Sirens", "n.", "PN", "SY-runz", "세이렌", "Magical bird-women whose tricky songs pulled sailors to the rocks.", True),
    ("styx", "Styx", "n.", "PN", "stiks", "스틱스 강", "The wide black river in the Underworld.", True),
    ("charon", "Charon", "n.", "PN", "KAIR-un", "카론", "The grim ferryman who rowed boats across the River Styx.", True),
    ("cerberus", "Cerberus", "n.", "PN", "SUR-bur-us", "케르베로스", "The giant three-headed dog guarding the Underworld gates.", True),
    ("hades", "Hades", "n.", "PN", "HAY-deez", "하데스", "The solemn king of the Underworld.", True),
    ("persephone", "Persephone", "n.", "PN", "pur-SEF-uh-nee", "페르세포네", "The kind queen of the Underworld.", True),
    ("underworld", "Underworld", "n.", "PN", "UN-dur-wurld", "지하 세계", "The quiet land of shadows deep beneath the earth.", True),
    ("lyra", "Lyra", "n.", "PN", "LY-ruh", "거문고자리", "The bright group of stars shaped like Orpheus's golden lyre.", True),
    ("lyre", "lyre", "n.", "KEY", "ly-ur", "리라 (작은 하프)", "A small ancient harp played by plucking strings with your fingers.", True),
    ("golden", "golden", "adj.", "KEY", "GOHL-dun", "황금빛의", "Shining bright yellow like real gold.", False),
    ("gentle", "gentle", "adj.", "KEY", "JEN-tul", "온화한, 부드러운", "Soft, kind, and careful, never rough or loud.", False),
    ("promise", "promise", "n.", "KEY", "PRAH-mis", "약속", "Words you give to say you will truly do something.", False),
    ("patience", "patience", "n.", "KEY", "PAY-shuns", "인내심", "Being able to wait calmly without rushing or getting upset.", True),
    ("trust", "trust", "v./n.", "KEY", "trust", "믿다, 신뢰", "To believe that someone or something will keep you safe and true.", False),
    ("kindness", "kindness", "n.", "KEY", "KYND-nis", "친절함", "Being warm, caring, and helpful to others.", False),
    ("brave", "brave", "adj.", "KEY", "brayv", "용감한", "Ready to do something hard even when you feel scared.", False),
    ("peace", "peace", "n.", "KEY", "pees", "평화", "A calm, quiet feeling with no fighting or anger.", False),
    ("shadow", "shadow", "n.", "KEY", "SHAD-oh", "그림자", "A dark shape or spirit where sunlight does not reach.", False),
    ("melody", "melody", "n.", "L1", "MEL-uh-dee", "멜로디, 가락", "A sweet tune made of musical notes.", False),
    ("strings", "strings", "n.", "L1", "stringz", "현, 줄", "Thin cords on a harp or guitar that make music when plucked.", False),
    ("plucked", "plucked", "v.", "L2", "plukt", "튕겼다", "Pulled a musical string gently with a finger to make a sound.", True),
    ("lullaby", "lullaby", "n.", "L2", "LUL-uh-by", "자장가", "A soft, slow song that helps someone fall asleep.", True),
    ("meadow", "meadow", "n.", "L1", "MED-oh", "초원, 들판", "A sunny open field full of green grass and wildflowers.", False),
    ("nymph", "nymph", "n.", "L2", "nimf", "요정", "A gentle nature spirit from Greek myths who lives in woods or streams.", True),
    ("slithered", "slithered", "v.", "L2", "SLITH-urd", "스르르 기어갔다", "Moved smoothly over the ground like a snake.", True),
    ("heel", "heel", "n.", "L1", "heel", "발뒤꿈치", "The back part of your foot.", False),
    ("spirit", "spirit", "n.", "L1", "SPEER-it", "영혼", "The invisible heart and life of a person.", False),
    ("mist", "mist", "n.", "L1", "mist", "안개", "A thin, cool cloud floating low near the ground.", False),
    ("echoing", "echoing", "adj.", "L2", "EK-oh-ing", "메아리치는", "Bouncing sounds back off cave or stone walls.", True),
    ("grim", "grim", "adj.", "L2", "grim", "엄숙한, 무서운", "Very serious, dark, and unfriendly looking.", True),
    ("stern", "stern", "adj.", "L2", "sturn", "엄격한", "Strict and serious, without a smile.", True),
    ("growled", "growled", "v.", "L1", "growld", "으르렁거렸다", "Made a low, angry sound in the throat.", False),
    ("snarled", "snarled", "v.", "L2", "snarld", "이빨을 드러내며 으르렁거렸다", "Showed teeth and made a fierce animal sound.", True),
    ("tiptoed", "tiptoed", "v.", "L1", "TIP-tohd", "살금살금 걸었다", "Walked very quietly on the tips of the toes.", False),
    ("towering", "towering", "adj.", "L2", "TOW-ur-ing", "우뚝 솟은", "Very tall and grand, rising high above you.", True),
    ("booming", "booming", "adj.", "L1", "BOO-ming", "우렁차게 울리는", "Very loud and deep like thunder.", False),
    ("respect", "respect", "n.", "KEY", "rih-SPEKT", "존중, 공경", "Showing polite care for someone important.", False),
    ("obey", "obey", "v.", "L1", "oh-BAY", "따르다, 지키다", "To follow a rule or listen to what someone asks.", False),
    ("impatient", "impatient", "adj.", "L2", "im-PAY-shunt", "조급한", "Having a hard time waiting calmly.", True),
    ("nervous", "nervous", "adj.", "L1", "NUR-vus", "긴장한, 불안한", "Feeling worried or jumpy about what might happen.", False),
    ("fading", "fading", "v.", "L1", "FAY-ding", "사라져 가는", "Slowly disappearing from sight like morning fog.", False),
    ("spell", "spell", "n.", "L1", "spel", "마법, 주문", "A magical power that makes people act in a trance.", False),
    ("oars", "oars", "n.", "L1", "orz", "노", "Long wooden paddles used to row a boat.", False),
    ("daze", "daze", "n.", "L2", "dayz", "멍한 상태", "A sleepy, confused feeling where you cannot think clearly.", True),
    ("poetry", "poetry", "n.", "L1", "POH-uh-tree", "시", "Beautiful words written with rhythm like a song.", False),
    ("willow", "willow", "n.", "L1", "WIL-oh", "버드나무", "A graceful tree with long, drooping green branches near water.", False),
    ("sparkling", "sparkling", "adj.", "L1", "SPAR-kling", "반짝이는", "Shining with tiny flashes of bright light.", False),
    ("breeze", "breeze", "n.", "L1", "breez", "산들바람", "A soft, pleasant wind.", False),
    ("worry", "worry", "n.", "KEY", "WUR-ee", "걱정", "An uneasy thought that something might go wrong.", False),
    ("peek", "peek", "v.", "L1", "peek", "슬쩍 엿보다", "To take a quick, secret look.", False),
]

# Compute page appearances for each vocab word
vocab_dict = {}
level_counts = {"KEY": 0, "PN": 0, "L1": 0, "L2": 0}
ruby_count = 0
for w, disp, pos, lvl, pron, ko, en, ruby in VOCAB_ENTRIES:
    pages_found = []
    for ch in chapters:
        full_ch = (ch["title"] + " " + " ".join(ch["lines"])).lower()
        if re.search(r'\b' + re.escape(w) + r'\b', full_ch):
            pages_found.append(ch["num"])
    if not pages_found:
        pages_found = [1]
    vocab_dict[w] = {
        "w": w,
        "display": disp,
        "lemma": "",
        "pos": pos,
        "level": lvl,
        "pron": pron,
        "ko": ko,
        "en": en,
        "pages": pages_found,
        "ruby": ruby
    }
    level_counts[lvl] = level_counts.get(lvl, 0) + 1
    if ruby:
        ruby_count += 1

vocab_data = {
    "stats": {
        "total_words": len(vocab_dict),
        "total_phrases": 0,
        "with_pron": len(vocab_dict),
        "ruby_words": ruby_count,
        "levels": level_counts
    },
    "dict": vocab_dict
}

with open(os.path.join(ROOT, 'data', 'vocab_data.js'), 'w', encoding='utf-8') as f:
    f.write("window.VOCAB_DATA = " + json.dumps(vocab_data, ensure_ascii=False, indent=2) + ";\n")

print(f"DONE! Chapters={len(chapters)}, Sentences={sentence_counter}, Total Scenes={len(all_scenes)}, 2x2 Sheets={(len(all_scenes)+3)//4}, Vocab={len(vocab_dict)}")
for p in range(1, len(chapters)+1):
    sc = scenes_by_page[str(p)]
    print(f"  Ch.{p}: {len(sc)} scenes")
