import json, os, re

ROOT = r'C:\Users\고보민\.gemini\antigravity\scratch\orpheus-reader'
SCENES_JS = os.path.join(ROOT, 'data', 'scenes_data.js')
SCENES_JSON = os.path.join(ROOT, 'data', 'scenes.json')
CHARS_JSON = os.path.join(ROOT, 'data', 'characters.json')
BGS_JSON = os.path.join(ROOT, 'data', 'backgrounds.json')

with open(CHARS_JSON, encoding='utf-8') as f:
    CHAR_MAP = {c['id']: c for c in json.load(f)['characters']}
with open(BGS_JSON, encoding='utf-8') as f:
    BG_MAP = {b['id']: b for b in json.load(f)['backgrounds']}

with open(SCENES_JS, encoding='utf-8') as f:
    old_by_page = json.loads(f.read().split('=', 1)[1].strip().rstrip(';'))

# Rich cinematic close-up / ECU / OTS / macro rotation for all NEW added scenes
CINEMATIC_CU_STYLES = [
    ("ECU (Extreme Close-Up Macro)", "100mm macro cinema lens, razor-thin shallow depth of field, tactile focus on fingers, golden lyre strings, eyes, tears, wildflowers, or footsteps, warm natural rim light"),
    ("CU (Intimate Emotional Close-Up)", "85mm anamorphic prime lens, tight expressive face-and-eyes portrait with natural skin pores, soft golden or cool slate bokeh background"),
    ("OTS (Over-the-Shoulder Cinematic Cut)", "50mm lens, dramatic over-the-shoulder perspective framing the subject's reaction with strong foreground depth"),
    ("Low-Angle Dramatic Close-Up", "35mm wide-close lens tilted upward, dramatic cinematic lighting and atmospheric haze emphasizing courage or awe"),
    ("Insert Detail Shot (Macro)", "85mm macro lens capturing an iconic story detail (lyre strings vibrating, snake scales, trembling hands, dark river ripples, flickering torchlight)"),
    ("Backlit Rim-Light Close-Up", "85mm cinema lens with glowing golden sunlight or cool subterranean mist rim-lighting hair and shoulders"),
]

# Chapter Opening Symbolic Title Shots (11 shots)
CH_OPENING_DIRECTIVES = {
    1: "ECU macro cinema shot of seven gleaming golden strings on an ancient Greek tortoiseshell lyre resting on a mossy Thracian stone bathed in warm morning sunbeams, shallow depth of field, 100mm lens",
    2: "Intimate cinematic close-up of a tiny songbird perched quietly on a sunlit oak branch listening as soft golden dust motes drift through warm Thracian forest light, 85mm lens",
    3: "Dramatic low-angle close-up of the carved wooden prow of the ancient Greek galley Argo cutting through misty Aegean blue waves with sea spray catching light, 35mm lens",
    4: "Macro cinematic close-up of tiny fresh white wildflowers gently floating on a sparkling sunlit Thracian forest stream with dappled willow shadows, 100mm lens",
    5: "Tense low ground-level macro close-up of bright yellow meadow wildflowers swaying above a warm sun-baked fieldstone casting a long dark afternoon shadow, 100mm lens",
    6: "Atmospheric backlit silhouette of a rugged dark limestone cave mouth in rocky Greek hills with cold gray subterranean mist curling outward into overcast daylight, 35mm lens",
    7: "Moody cinematic close-up of mirror-black River Styx water rippling gently beneath drifting silver mist and the warm amber reflection of a distant ferry lantern, 85mm lens",
    8: "Monumental low-angle close-up of a flickering bronze brazier casting warm amber flames against towering black obsidian columns in the silent Hall of Hades, 50mm lens",
    9: "Dramatic close-up of King Hades's pale hand raised solemnly beside his dark iron bident scepter in flickering torchlight, deep shadows behind, 85mm lens",
    10: "Iconic backlit cinematic shot from inside a dark echoing stone tunnel looking straight toward a blazing golden circle of morning sunlight at the cave exit, 35mm lens",
    11: "Serene nocturnal wide-to-close upward shot of gleaming golden stars forming the Lyra constellation above quiet silhouetted Thracian hills at twilight, 35mm film photography",
}

def split_text_half(text):
    """Split a 9+ word sentence cleanly into 2 balanced halves at a natural clause/phrase boundary."""
    words = text.split()
    if len(words) < 7:
        return None
    mid = len(text) / 2
    patterns = [
        r'(,\s+)',
        r'(\s+(?:and|but|yet|so|because|as|while|before|until|who|where|when|that|with|from|into|onto|toward|near|like|for|to)\s+)',
    ]
    for pat in patterns:
        best = None
        best_dist = 1e9
        for m in re.finditer(pat, text):
            pos = m.start()
            if pat == r'(,\s+)':
                left = text[:m.end()].strip()
                right = text[m.end():].strip()
            else:
                left = text[:m.start()].strip()
                right = text[m.start():].strip()
            if len(left.split()) >= 3 and len(right.split()) >= 3:
                d = abs(pos - mid)
                if d < best_dist:
                    best_dist = d
                    best = (left, right)
        if best:
            return best
    # fallback clean word midpoint
    k = len(words) // 2
    return (" ".join(words[:k]), " ".join(words[k:]))

new_by_page = {}
new_cinematic_jobs = []  # exactly 104 new scenes -> 26 2x2 sheets
c_counter = 0
global_scene_num = 0

def make_new_c_scene(page_num, sent_id, line_text, chars, bg_id, custom_directive=None, is_opening=False, beat_idx=2, beat_total=2):
    global c_counter, global_scene_num
    c_counter += 1
    global_scene_num += 1
    cid = f"c{c_counter:03d}"
    sid = f"s{global_scene_num:03d}"

    shot_name, shot_desc = CINEMATIC_CU_STYLES[(c_counter - 1) % len(CINEMATIC_CU_STYLES)]
    char_tokens = " ".join(CHAR_MAP[c]['prompt_token'] + "." for c in chars if c in CHAR_MAP)
    bg_token = BG_MAP[bg_id]['prompt_token']

    if custom_directive:
        prompt = (
            f"{custom_directive}. "
            f"Photorealistic 35mm Kodak Portra live-action ancient Greek cinema still, natural lighting, no text, no watermarks."
        )
        shot_label = "Chapter Opening Cinematic Shot"
    else:
        prompt = (
            f"{shot_name}, {shot_desc}. "
            f"Cinematic close-up emotional/action beat for: {line_text} "
            f"{char_tokens} Setting: {bg_token}. "
            f"Photorealistic 35mm Kodak Portra live-action ancient Greek cinema still, authentic textures, natural lighting, no text, no watermarks."
        )
        shot_label = shot_name

    new_cinematic_jobs.append({
        "c_id": cid,
        "scene_id": sid,
        "page": page_num,
        "sentence_id": sent_id,
        "text": line_text,
        "shot_type": shot_label,
        "prompt": prompt
    })

    return {
        "scene_id": sid,
        "page": page_num,
        "sentence_id": sent_id,
        "beat_index": beat_idx,
        "beat_total": beat_total,
        "is_stanza_start": is_opening,
        "is_stanza_end": True,
        "image_path": f"illustrations/{cid}.png",
        "shot_type": shot_label,
        "characters": chars,
        "background": bg_id,
        "lines": [{
            "plain": line_text,
            "html": line_text,
            "indent": 0,
            "is_opening": is_opening
        }]
    }

# Pass 1: Separate 11 chapter titles (+11) + Split 55 long 1-beat sentences (+55) = +66
# Pass 2: Add +38 Climax Close-Up / ECU / Reaction Insert cuts on the longest/most dramatic existing beats!
# First identify the 38 highest-impact beats across Ch.1-11 that aren't already in the 55 1-beat splits
# so total new scenes = 11 + 55 + 38 = EXACTLY 104 (26 x 4)!

climax_candidates = []
for p in range(1, 12):
    for s in old_by_page[str(p)]:
        txt = s['lines'][-1]['plain']
        # Pick 2-beat scenes that still have >= 8 words and rich visual/emotional keywords
        if s.get('beat_total', 1) == 2 and len(txt.split()) >= 7:
            score = len(txt.split())
            if any(k in txt.lower() for k in ['lyre', 'strings', 'snake', 'tear', 'hades', 'persephone', 'cerberus', 'charon', 'sirens', 'look back', 'sunlight', 'cave', 'mist', 'eurydice', 'whispered', 'smile', 'stars', 'heart', 'wolf', 'wolves', 'deer', 'oak', 'river', 'promise', 'scared', 'sleep']):
                score += 10
            climax_candidates.append((score, p, s['scene_id']))

climax_candidates.sort(reverse=True)
chosen_climax_old_ids = set(x[2] for x in climax_candidates[:38])

for p in range(1, 12):
    pstr = str(p)
    new_list = []
    for idx, s in enumerate(old_by_page[pstr]):
        old_img = s['image_path']
        chars = s.get('characters', ['orpheus'])
        bg_id = s.get('background', 'thrace_woods')
        sent_id = s.get('sentence_id', f'ch{p:02d}_s{idx+1:02d}')

        # Case A: Chapter opening merged scene -> split title into its own dedicated cinematic opening shot!
        if len(s['lines']) == 2 and s['lines'][0].get('is_opening'):
            title_txt = s['lines'][0]['plain']
            body_txt = s['lines'][1]['plain']
            # 1) New standalone chapter opening title card
            new_list.append(make_new_c_scene(
                p, f'ch{p:02d}_title', title_txt, chars, bg_id,
                custom_directive=CH_OPENING_DIRECTIVES[p], is_opening=True, beat_idx=1, beat_total=1
            ))
            # 2) Existing image keeps the body line
            global_scene_num += 1
            kept = dict(s)
            kept['scene_id'] = f's{global_scene_num:03d}'
            kept['image_path'] = old_img
            kept['lines'] = [s['lines'][1]]
            new_list.append(kept)
            continue

        body_txt = s['lines'][-1]['plain']

        # Case B: 1-beat sentence with >=9 words -> keep existing image for 1st half, add new CU/ECU for 2nd half!
        if s.get('beat_total', 1) == 1 and len(body_txt.split()) >= 9:
            halves = split_text_half(body_txt)
            if halves:
                left, right = halves
                global_scene_num += 1
                kept = dict(s)
                kept['scene_id'] = f's{global_scene_num:03d}'
                kept['image_path'] = old_img
                kept['beat_index'] = 1
                kept['beat_total'] = 2
                kept['is_stanza_end'] = False
                kept['lines'] = [{"plain": left, "html": left, "indent": 0, "is_opening": False}]
                new_list.append(kept)

                new_list.append(make_new_c_scene(p, sent_id, right, chars, bg_id, is_opening=False, beat_idx=2, beat_total=2))
                continue

        # Case C: Chosen Climax 2-beat scene -> split into 2 ultra-cinematic close-up beats!
        if s['scene_id'] in chosen_climax_old_ids:
            halves = split_text_half(body_txt)
            if halves:
                left, right = halves
                global_scene_num += 1
                kept = dict(s)
                kept['scene_id'] = f's{global_scene_num:03d}'
                kept['image_path'] = old_img
                kept['is_stanza_end'] = False
                kept['lines'] = [{"plain": left, "html": left, "indent": 0, "is_opening": False}]
                new_list.append(kept)

                new_list.append(make_new_c_scene(p, sent_id, right, chars, bg_id, is_opening=False, beat_idx=s.get('beat_index', 2)+1, beat_total=s.get('beat_total', 2)+1))
                continue

        # Default: keep existing scene as-is
        global_scene_num += 1
        kept = dict(s)
        kept['scene_id'] = f's{global_scene_num:03d}'
        kept['image_path'] = old_img
        new_list.append(kept)

    new_by_page[pstr] = new_list

# Build 26 2x2 sheets for the 104 new cinematic close-up scenes
cinematic_sheets = []
for i in range(0, len(new_cinematic_jobs), 4):
    chunk = new_cinematic_jobs[i:i+4]
    num = i // 4 + 1
    sid = f'cinematic_{num:03d}'
    labels = ['Top-Left (Panel 1)', 'Top-Right (Panel 2)', 'Bottom-Left (Panel 3)', 'Bottom-Right (Panel 4)']
    plines = [f"{lbl}: {item['prompt']}" for lbl, item in zip(labels, chunk)]
    prompt = (
        "16:9 widescreen cinematic storyboard sheet. STRICT LAYOUT RULE: Place a clean 2x2 grid of 4 equal-sized photorealistic cinema frames occupying ONLY the LEFT 86% of the canvas, separated by thin crisp pure white (#FFFFFF) center dividers. Leave the RIGHTMOST 14% of the canvas completely empty solid pure white (#FFFFFF) blank margin with nothing drawn in it. "
        "STYLE LOCK: Photorealistic 35mm Kodak Portra live-action ancient Greek cinema photography across all 4 panels, emphasis on expressive close-ups, macro details, and shallow depth of field, NO text, NO captions, NO speech bubbles, NO borders outside the white dividers.\n"
        + "\n".join(plines)
    )
    cinematic_sheets.append({
        "sheet_id": sid,
        "filename": f"{sid}.png",
        "c_ids": [x['c_id'] for x in chunk],
        "prompt": prompt
    })

# Save staging files (we'll swap scenes_data.js once all 104 new panels are generated & verified!)
with open(os.path.join(ROOT, 'data', 'scenes_data_v2_320.js'), 'w', encoding='utf-8') as f:
    f.write("window.SCENES_BY_PAGE = " + json.dumps(new_by_page, ensure_ascii=False, indent=2) + ";\n")

with open(os.path.join(ROOT, 'data', 'cinematic_sheets_26.json'), 'w', encoding='utf-8') as f:
    json.dump(cinematic_sheets, f, ensure_ascii=False, indent=2)

# Copy cinematic_sheets_26.json to Aside pwd
aside_pwd = r'C:\Users\고보민\.aside\u\0\sessions\2026-12-18_gfcgH2akQjR2jMDA'
if os.path.exists(aside_pwd):
    with open(os.path.join(aside_pwd, 'cinematic_sheets_26.json'), 'w', encoding='utf-8') as f:
        json.dump(cinematic_sheets, f, ensure_ascii=False, indent=2)

print(f"TOTAL SCENES V2: {global_scene_num} (Existing 216 + New {len(new_cinematic_jobs)} = {216 + len(new_cinematic_jobs)})")
print(f"NEW 2x2 CINEMATIC SHEETS: {len(cinematic_sheets)} (last sheet panels: {len(cinematic_sheets[-1]['c_ids'])})")
for p in range(1, 12):
    print(f"  Ch.{p}: {len(new_by_page[str(p)])} scenes")
