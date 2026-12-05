"""Production bridge. Qwen4 authors the film and its production materials."""
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / ".work"
SKILLS = Path("C:/Users/ryo-n/.codex/skills")
sys.path.insert(0, str(ROOT.parent / "qwen4-showcase" / ".work"))
import generate

generate.WORK = WORK

SYSTEM = """You are Qwen4-35B-A3B, the sole creative author and director of an original
Japanese limited-animation short film. You make the creative decisions, including
theme, screenplay, storyboarding, previs, production prompts and finish. MiniMax
H3 will render the actual final animated shots. Respect the given data formats and
write concrete action, continuity and timing that a shot generator can execute."""


def skill_context():
    dramatic = (SKILLS / "screenwriting-storyboard" / "SKILL.md").read_text(encoding="utf-8")
    stage = dramatic.split("## 調べた技法を創作に使う", 1)[1]
    animation = (SKILLS / "screenwriting-storyboard" / "references" / "媒体ごとの演出と絵コンテ.md").read_text(encoding="utf-8")
    format_notes = (SKILLS / "video-storyboard-forge" / "references" / "format.md").read_text(encoding="utf-8")
    forge = (SKILLS / "video-storyboard-forge" / "SKILL.md").read_text(encoding="utf-8")
    process = forge.split("## 作業手順", 1)[1].split("## 実行例", 1)[0]
    direction = forge.split("## 演出設計", 1)[1].split("## 部分修正", 1)[0]
    return "\n\n".join([stage, animation, process, direction, format_notes.split("## 音声キュー", 1)[0]])


def call(tag, content, limit):
    text, receipt = generate.ask([
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": content},
    ], tag, limit)
    data = json.loads(text)
    (WORK / f"{tag}-result.json").write_text(json.dumps(receipt, ensure_ascii=False), encoding="utf-8")
    return data


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def screenplay():
    prompt = """Choose a compelling theme yourself and write the screenplay of one coherent
original Japanese short anime. This is the final work in an absurd creative coding
showcase. Aim for a sincere, funny or moving story that earns its metaphor through
visible actions. Creative freedom is yours. No imitation of an established title or
characters. One simple, unmistakable protagonist silhouette, one other presence at
most, a few repeated props, three manageable locations. Lightweight authored 2D
anime with elegant low-motion staging, decisive layouts and occasional flourishes.
Avoid continuous talking heads; prefer a story that reads by action, precise foley
and at most a few genuine Japanese lines. The final movie will be 26 different
MiniMax H3 shots, with 170 usable frames each at 24fps, total 4420 frames / 184.17s.
All dramatic action must be distinct. Titles and credits are brief overlays on
the real scenes. Use 5 dramatic sequences, cuts 01–05, 06–10, 11–15, 16–20,
21–26, which will be detailed later. Each scene needs an actual irreversible turn
or meaningful new observation. Feed crosscut continuity by screen direction, prop
state, repeated silhouette and sound bridges. Give the conclusion a readable
consequence rather than an abrupt blackout. No on-image letters in generated
shots; exact Japanese lines and titles, if any, can be composited in post.

Return only JSON. Keys `title`, `theme`, `logline`, `treatment`, `style_ja`,
`style_en`, `character_bible_en`, `continuity_rules`, `locations`, `sequences`,
`script`, `sound_arc`, `credits`. `sequences` has exactly 5 objects containing
`first`, `last`, `goal`, `turn`, `entry`, `exit`; cuts are integer 1 through 26.
`script` is a real Japanese screenplay complementary to the beat sheet, array of
5 objects with `heading`, `description`, `dialogue` (array with `speaker`,`line`),
and `sound`. `locations` and the continuity bible must designate spatial/lighting
anchors and prop states. Use Japanese except fields explicitly suffixed _en.

Production skills to follow:
""" + skill_context()
    data = call("screenplay", prompt, 9000)
    expected = [(1, 5), (6, 10), (11, 15), (16, 20), (21, 26)]
    if [(x["first"], x["last"]) for x in data["sequences"]] != expected:
        raise ValueError("Invalid sequence coverage")
    if len(data["script"]) != 5:
        raise ValueError("Missing finished screenplay scenes")
    save(ROOT / "screenplay.json", data)
    print(data["title"], "screenplay ready", flush=True)


def lock_screenplay():
    path = ROOT / "screenplay.json"
    initial = json.loads(path.read_text(encoding="utf-8"))
    prompt = """You wrote the following screenplay. Lock a production-ready revision, keeping
the title, mood, the bathhouse, the elderly observer, the small flame and five
sequence ranges exactly as intended. Fix a continuity and plausibility issue:
do not imply water is a practical way to warm or revive open lamp fire. The
physical cause of its faltering is a draft visible in steam, and the credible
action is closing the existing sliding door or repositioning a wind screen,
without handling or pouring into any oil lamp. Keep the role of warm water as a
parallel observed in reflections and sound. Keep Sato consistent throughout in
a closed navy bath robe with the same cream cord and glasses on forehead, bare
feet and fully covered body. He can sit and put feet into water or be framed
above the bath surface; prefer a silent visual performance. No scene with a
real person bathing unclothed. Make it easy to draw the person and the same two
rooms in stable poses at lightweight resolution. Maintain 26 distinct cuts,
184.167 seconds, dramatic progression and final choice. Use cinematic 2D craft
from the supplied scripts, notably eye lines, negative space, key poses and
sound cues. Use natural Japanese throughout Japanese fields (no Simplified Chinese
characters such as 钟, 汤, 动, 这样, 磨砂玻璃, 很小). Return ONLY the exact
same top-level JSON schema keys as the original screenplay (do NOT add a shots
array or any extra top-level keys).

Your original screenplay:
""" + json.dumps(initial, ensure_ascii=False)
    revised = call("locked-screenplay", prompt, 12000)
    intervals = [(item["first"], item["last"]) for item in revised["sequences"]]
    if intervals != [(1, 5), (6, 10), (11, 15), (16, 20), (21, 26)]:
        raise ValueError("Invalid sequence coverage after continuity revision")
    if revised["title"] != initial["title"] or len(revised["script"]) != 5:
        raise ValueError("Screenplay revision did not retain the complete film")
    save(WORK / "screenplay-first-draft.json", initial)
    save(path, revised)
    print("Screenplay continuity checked and locked", flush=True)


BOARD_CONTRACT = """Each cut has a `board` planning object with these exact fields:
`location` one of wash/bath/passage, `framing` one of wide/medium/close/detail,
`vantage` one of frontal/profile/overhead/low, `focus` one of room/person/flame/door/water/steam,
`pose` one of none/stand/walk/kneel/sit/reach/hands, `facing` one of left/right,
`person_x` and `person_y` numeric 0..1 (feet or seat anchor), `person_scale`
numeric 0.1..1.7, `flame` one of none/guttering/low/steady, `door` one of
ajar/closed, `warmth` numeric 0..1, and `light_x` and `light_y` numeric 0..1
for the focal flame, reflection or doorway illumination. The art program draws
actual independent 2D compositions for these layout instructions. In extreme
close-ups pose can be none or hands. A visible character's outfit is consistent.
"""


def shot_plan(number):
    story = json.loads((ROOT / "screenplay.json").read_text(encoding="utf-8"))
    section = story["sequences"][number - 1]
    prompt = f"""Direct sequence {number} of our film, from cut {section['first']} to
{section['last']}, inclusive. Return only a JSON array of the complete cuts.
Each cut exactly 170 frames at 24 fps. Provide `id` C001 format, `duration_frames`,
`scene`, `camera` object with `framing`,`angle`,`movement`, `action`, `dialogue`,
`sound`, `on_screen_text`, `notes` (Japanese strings), `board`, `h3_prompt`
(English, as three labeled sections `integrated_multimodal_description:`,
`overall_soundscape:`, `non_diegetic_music:`), and `cues` (array of real short
timing cues with `start_frame`, `end_frame`, `description`, optionally `audio`
with `source.effect` one of bell, footstep, cloth, clock_tick and `gain_db`).
Prompt in English except exact Japanese dialogue if strictly necessary. The shot
uses FL2VA with the supplied visual storyboard as its real first frame; EVERY
`h3_prompt` MUST explicitly include the literal token `<Picture 1>` (for example,
start `integrated_multimodal_description:` with `Starting from <Picture 1>, ...`).
`dialogue` must be a string (use `""` when silent). Preserve the simple line-art subject and
screen direction precisely. One clear action and one visual effect, planned
start/mid/end phrased in natural chronological guidance with an observable finish.
Avoid mid-shot viewpoint swaps, added subjects, flashy moves, and written words.
Tone miniature and modestly animated. Native H3 audio is diegetic foley, no music;
consistent low-volume bath ambience. Favour hard cuts and bridges from room tone.
Consider eyeline, dark-to-light beats, and purposeful inserts. Do not recast or
repeat the same board layout across cuts. Title and credits later are post overlays.
Each H3 production clip will generate 175 frames then trim to 170.
""" + BOARD_CONTRACT + "\nLocked screenplay:\n" + json.dumps(story, ensure_ascii=False) + \
        "\nProduction skills:\n" + skill_context()
    cuts = call(f"cuts-{number}", prompt, 12000)
    ids = [f"C{i:03}" for i in range(section["first"], section["last"] + 1)]
    if [item["id"] for item in cuts] != ids:
        raise ValueError("Sequence cut identities disagree with screenplay")
    for cut in cuts:
        if cut["duration_frames"] != 170 or "<Picture 1>" not in cut["h3_prompt"]:
            raise ValueError(f"Invalid duration or keyframe for {cut['id']}")
    save(WORK / f"cuts-{number}.json", cuts)
    print(f"Sequence {number}: {len(cuts)} authored cuts", flush=True)


def author_program(part):
    story = json.loads((ROOT / "screenplay.json").read_text(encoding="utf-8"))
    if part == "boards":
        prompt = """Write the complete standalone Python program creating our 26 actually drawn
full-color anime storyboard frames. Use Pillow primitives and vector interior
drawing rasterized to 768x432 PNG, locally. Original thin ink contours, late-night
washed indigo, chalk tiles and sparing warm vermilion, Japanese limited-animation
layout style. Illustrate our particular three locations—not generic diagrams.
Invent original details: tile runs, stalls/stools/bath ledge, realistic wet sheen,
geometry of the shoji/door, steam leaking along eye line, aging in the woodwork.
The 78-year-old has unmistakable gently stooped head, eyebrows/nose and glasses
pushed onto forehead, closed navy robe and cream waist cord. Face detail at close
distance, readable at small scale. Draw from a small family of intentional poses;
same design each time. Draw actual close-ups of flame, fingers, water/reflections,
door and steam in addition to wide compositions. Respond to exact board layout fields.
No text, lettering, subtitles or storyboard labels in PNGs. Make storyboard image
composition strong enough that MiniMax can use each as the true frame-zero reference.
One main drawing function per location/subject rather than 26 copies. Use per-cut
intent for meaningful variations. A subtle repeatable brush or grain is welcome.
Program takes one argument ROOT. It reads ROOT/.work/cuts-1.json through cuts-5.json,
each a list of cuts with id and board. It creates ROOT/boards/C001.png ... C026.png.
Allow optional --pilot that draws one standalone pilot PNG ROOT/.work/pilot.png
from an artist-chosen representative composition and is runnable before cuts exist.
Keep the implementation concise, clean, and modular (roughly 350-550 lines total)
using shared drawing helpers so the complete source finishes cleanly without
truncation. Check all helper parameter names before returning.
Return only raw Python source (not JSON). Reuse Pillow only and standard library.
""" + BOARD_CONTRACT
        filename, limit = "draw_boards.py", 16000
    elif part == "finish":
        prompt = """Write the complete Python program finishing the actual Japanese anime
film. Input CLI single argument ROOT. Twenty-six real MiniMax H3 output MP4 files
at ROOT/clips/C001.mp4 through C026.mp4, including stereo native sound. Trim each
independently to exactly 170 frames at 24fps, correct any trailing AAC duration,
convert to 768x432 using a restrained non-AI scale. No frame repetitions to fill
missing material: explicitly fail if any shot has fewer than 170 frames. Use
ffprobe real frame/sample counts. Native foley is the sound source, normalize a
little per-shot and apply fast click-suppressing audio edge fades, preserving room
tone, spatial consistency, pauses and the final settling sound. You may tie the
spaces together with a very quiet original bed synthesized using Python and NumPy
if tasteful; no music is necessary. Give the movie an understated Japanese opening
title and final credits over the real moving images, with exact legible Japanese
as applicable and production roles Qwen4 and MiniMax H3, using Pillow and a local
Japanese font or FFmpeg ASS. User wants 3+ minutes, output exactly 4420 frames at
24fps without adding padding/title-only frames. MP4 H264 yuv420p and AAC stereo,
faststart. Use Windows-compatible subprocess list args, short filter expressions,
cross-platform temp handling, deterministic ordering and meaningful error messages.
Write ROOT/final.mp4 via temporary workspace with no output on failure. Title and
credits are read from ROOT/screenplay.json. Expect mixture of physically deliberate
stillness and slow real motion, avoid excessive transitions and artificial sound.
Return only raw Python source, no fenced explanation or JSON.
"""
        filename, limit = "finish.py", 8500
    else:
        raise ValueError("Expected boards or finish")
    prompt += "\nProduction screenplay:\n" + json.dumps(story, ensure_ascii=False)
    code, receipt = generate.ask([
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": prompt},
    ], part + "-program", limit)
    compile(code, filename, "exec")
    (WORK / filename).write_text(code, encoding="utf-8")
    save(WORK / f"{part}-program-result.json", receipt)
    print(f"{part} program authored", flush=True)


def repair_program(part, notes):
    filename = "draw_boards.py" if part == "boards" else "finish.py"
    existing = (WORK / filename).read_text(encoding="utf-8")
    prompt = f"""Fix the bugs listed below in `{filename}` while preserving the existing
creative style, architecture, and contracts. Return ONLY the complete fixed raw
Python source (no Markdown fences, no JSON, no commentary).

Bugs to fix:
{notes}

Existing `{filename}`:
{existing}
"""
    code, receipt = generate.ask([
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": prompt},
    ], f"{part}-repair", 15000)
    compile(code, filename, "exec")
    (WORK / filename).write_text(code, encoding="utf-8")
    save(WORK / f"{part}-repair-result.json", receipt)
    print(f"{part} program repaired", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["lock"]:
        lock_screenplay()
    elif len(sys.argv) == 3 and sys.argv[1] == "cuts":
        shot_plan(int(sys.argv[2]))
    elif len(sys.argv) == 2 and sys.argv[1] in {"boards", "finish"}:
        author_program(sys.argv[1])
    elif len(sys.argv) == 4 and sys.argv[1] == "repair" and sys.argv[2] in {"boards", "finish"}:
        repair_program(sys.argv[2], sys.argv[3])
    else:
        screenplay()
