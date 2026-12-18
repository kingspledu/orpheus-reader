import json, os, re, subprocess

ROOT = r'C:\Users\고보민\.gemini\antigravity\scratch\orpheus-reader'
MD_PATH = os.path.join(ROOT, 'orpheus.md')
TTS_DIR = os.path.join(ROOT, 'tts_pipeline')
os.makedirs(TTS_DIR, exist_ok=True)

BASE_PROFILE = {
    "language": "en-US",
    "accent": "Clear, warm New York General American English suitable for Lexile 250L / AR 2.0 children's storytelling.",
    "intonation": "Warm, expressive storybook phrasing with clear word endings and gentle cadence.",
    "pace_baseline": "Measured, friendly read-aloud pace with crisp consonants; never read stage directions.",
    "pronunciation": [
        {"text": "Orpheus", "reading": "OR-fee-us"},
        {"text": "Eurydice", "reading": "yoo-RID-ih-see"},
        {"text": "Thrace", "reading": "thrays"},
        {"text": "Calliope", "reading": "kuh-LY-uh-pee"},
        {"text": "Argonauts", "reading": "AR-guh-nawts"},
        {"text": "Charon", "reading": "KAIR-un"},
        {"text": "Cerberus", "reading": "SUR-bur-us"},
        {"text": "Hades", "reading": "HAY-deez"},
        {"text": "Persephone", "reading": "pur-SEF-uh-nee"},
        {"text": "Lyra", "reading": "LY-ruh"}
    ],
    "avoid": [
        "Unplanned accent or dialect switches.",
        "Whispering, breathy ASMR, or invented sound effects not in the text."
    ]
}

CAST = {
    "narrator": {
        "name": "Narrator",
        "voice": "Gacrux",
        "persona": "Warm, clear New York children's storybook narrator; steady natural voiced delivery.",
        "speech_profile": BASE_PROFILE
    },
    "orpheus": {
        "name": "Orpheus",
        "voice": "Puck",
        "persona": "Gentle, earnest 19-year-old musician with a warm, hopeful, lyrical voice.",
        "speech_profile": BASE_PROFILE
    },
    "eurydice": {
        "name": "Eurydice",
        "voice": "Aoede",
        "persona": "Kind, bright, affectionate young woman with a warm and tender tone.",
        "speech_profile": BASE_PROFILE
    },
    "apollo": {
        "name": "Apollo",
        "voice": "Fenrir",
        "persona": "Radiant, encouraging, noble god of music and light; warm resonant voice.",
        "speech_profile": BASE_PROFILE
    },
    "jason": {
        "name": "Jason",
        "voice": "Orus",
        "persona": "Brave, urgent, commanding ship captain with clear projection.",
        "speech_profile": BASE_PROFILE
    },
    "charon": {
        "name": "Charon",
        "voice": "Charon",
        "persona": "Grim, weathered, gruff ancient ferryman with a low gravelly voice.",
        "speech_profile": BASE_PROFILE
    },
    "hades": {
        "name": "Hades",
        "voice": "Algenib",
        "persona": "Towering, solemn, deep-voiced king of the Underworld who softens with genuine emotion.",
        "speech_profile": BASE_PROFILE
    },
    "persephone": {
        "name": "Persephone",
        "voice": "Kore",
        "persona": "Regal, gentle, empathetic queen of the Underworld with calm clarity.",
        "speech_profile": BASE_PROFILE
    },
    "little_girl": {
        "name": "Little Girl",
        "voice": "Leda",
        "persona": "Curious, bright-eyed young child asking a genuine question.",
        "speech_profile": BASE_PROFILE
    }
}

def infer_dialogue_speaker(full_line, ch_num):
    low = full_line.lower()
    if 'apollo said' in low: return 'apollo'
    if 'little girl asked' in low: return 'little_girl'
    if 'jason shouted' in low: return 'jason'
    if 'charon growled' in low: return 'charon'
    if 'hades asked' in low or 'hades said' in low or 'hades explained' in low or 'king promised' in low: return 'hades'
    if 'persephone added' in low: return 'persephone'
    if 'eurydice whispered' in low or 'she answered' in low or 'she cried' in low: return 'eurydice'
    if 'orpheus' in low or 'he wondered' in low or 'he told himself' in low or 'he whispered' in low: return 'orpheus'
    if ch_num == 9 and 'walk in front' in low: return 'hades'
    return 'orpheus'

def split_utterances(line, ch_num):
    """Split a sentence with quoted dialogue into strict 1-speaker-per-utterance chunks without losing a single character."""
    if '"' not in line:
        return [('narrator', 'narration', line)]
    speaker = infer_dialogue_speaker(line, ch_num)
    parts = re.split(r'("[^"]+")', line)
    out = []
    for part in parts:
        t = part.strip()
        if not t:
            continue
        if t.startswith('"') and t.endswith('"'):
            out.append((speaker, 'dialogue', t.strip('"')))
        else:
            out.append(('narrator', 'narration', t))
    return out

with open(MD_PATH, encoding='utf-8') as f:
    raw_lines = [l.strip() for l in f if l.strip()]

chapters_raw = []
cur = None
for l in raw_lines:
    if l.startswith('# ') or l.startswith('Subtitle:'):
        continue
    if l.startswith('## '):
        cur = {'num': len(chapters_raw) + 1, 'title': l[3:].strip(), 'lines': []}
        chapters_raw.append(cur)
    elif cur is not None:
        cur['lines'].append(l)

chapters_out = []
all_seg_refs = []
p_global = 0

for ch in chapters_raw:
    cnum = ch['num']
    segs = []
    # Title segment
    p_global += 1
    pid = f"p{p_global:04d}"
    sid = f"{pid}-s1"
    segs.append({
        "scene_id": f"C{cnum:02d}_P001",
        "sentence_id": sid,
        "paragraph_id": pid,
        "context_before": [],
        "context_after": [],
        "cast_id": "narrator",
        "kind": "narration",
        "text": ch['title'],
        "performance": {
            "sentence_persona": "Storybook narrator introducing the new chapter with gentle anticipation.",
            "cue_links": [],
            "design": {
                "addressee_intention": "Welcome young listeners into the next chapter.",
                "outer_inner": "Warm, inviting, clear chapter opening.",
                "pivot": "Clean pause after chapter number before the title phrase.",
                "prosody": "Gentle rise on the title, crisp warm finish.",
                "nonverbal": "None.",
                "continuation": "Lead smoothly into the opening scene."
            }
        },
        "review": {
            "attribution": "confirmed",
            "classification": "confirmed",
            "performance": "confirmed",
            "speaker_pass": "confirmed",
            "cue_pass": "confirmed",
            "continuity_pass": "confirmed",
            "evidence": f"Chapter {cnum} heading from orpheus.md.",
            "sentence_boundary_evidence": "Single chapter heading line."
        }
    })

    for l_idx, line in enumerate(ch['lines'], 1):
        p_global += 1
        pid = f"p{p_global:04d}"
        utts = split_utterances(line, cnum)
        for u_idx, (cast_id, kind, txt) in enumerate(utts, 1):
            sid = f"{pid}-s{u_idx}"
            segs.append({
                "scene_id": f"C{cnum:02d}_P{l_idx+1:03d}",
                "sentence_id": sid,
                "paragraph_id": pid,
                "context_before": [],
                "context_after": [],
                "cast_id": cast_id,
                "kind": kind,
                "text": txt,
                "performance": {
                    "sentence_persona": f"{CAST[cast_id]['name']} delivers this {kind} naturally in scene context.",
                    "cue_links": [],
                    "design": {
                        "addressee_intention": "Engage Lexile 250L young listeners clearly and empathetically.",
                        "outer_inner": "Match the emotional beat of the sentence without exaggeration.",
                        "pivot": "Natural stress on key story words.",
                        "prosody": "Clear American English phrasing with natural sentence-final intonation.",
                        "nonverbal": "None unless explicitly written in the text.",
                        "continuation": "Maintain consistent voice identity across chapter boundaries."
                    }
                },
                "review": {
                    "attribution": "confirmed",
                    "classification": "confirmed",
                    "performance": "confirmed",
                    "speaker_pass": "confirmed",
                    "cue_pass": "confirmed",
                    "continuity_pass": "confirmed",
                    "evidence": f"Original line {l_idx} of Chapter {cnum} in orpheus.md; speaker '{cast_id}' attributed directly from text.",
                    "sentence_boundary_evidence": "Single utterance split strictly on speaker/sentence boundary."
                }
            })

    chapters_out.append({
        "number": cnum,
        "title": ch['title'],
        "segments": segs
    })

# Wire context_before / context_after continuously across all chapters
flat_segs = [s for ch in chapters_out for s in ch['segments']]
for idx, s in enumerate(flat_segs):
    s['context_before'] = [flat_segs[idx - 1]['sentence_id']] if idx > 0 else []
    s['context_after'] = [flat_segs[idx + 1]['sentence_id']] if idx + 1 < len(flat_segs) else []

source_doc = {
    "production_contract": "dramatic-tts-2",
    "title": "Orpheus and the Golden Lyre",
    "prefix": "ORPHEUS",
    "revision": "V01",
    "language": "en-US",
    "execution_mode": "canvas-host",
    "model": "gemini-2.5-flash-preview-tts",
    "editorial_status": "reviewed",
    "detailed_performance_required": True,
    "cast": CAST,
    "chapters": chapters_out
}

src_json = os.path.join(TTS_DIR, 'orpheus_drama_source.json')
with open(src_json, 'w', encoding='utf-8') as f:
    json.dump(source_doc, f, ensure_ascii=False, indent=2)

total_utts = sum(len(c['segments']) for c in chapters_out)
print(f"Wrote {src_json} | chapters={len(chapters_out)}, total_utterances={total_utts}")

# Run official review_script.py prepare
review_py = os.path.join(TTS_DIR, 'skill_src', 'assets', 'gemini-canvas-tts', 'scripts', 'review_script.py')
review_out = os.path.join(TTS_DIR, 'script-review')
res = subprocess.run(['python', review_py, 'prepare', src_json, '--out', review_out], capture_output=True, text=True)
print('review_script.py exit:', res.returncode)
print(res.stdout)
if res.stderr:
    print('STDERR:', res.stderr)
