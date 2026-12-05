"""Apply narrow viewer repairs authored as literal edits by Qwen4."""
import json
from generate import ask, WORK, ROOT, SYSTEM, read_jobs

REVIEW = {
    "15": {
        "windows": [(10, 24), (35, 55), (286, 361), (401, 421)],
        "issue": """The new film's actual 1280x720 captures cut away the right and bottom
two-thirds because renderer.setSize fixes the canvas at 1920x1080 until resize.
Size the initial renderer and camera aspect to the actual viewport, like the
existing resize listener. Independently the early courier is far left of the
interpolated camera target, while the last camera jumps to z=-50 when the
important ship and mail are at z=-28. Keep the authored four beats and all objects,
but reframe using cx/cy/cz and the actual letter and desk positions. Anchor shots
1–2 on the ship with wide then closer offsets from it. In shot 3 aim between
letter.position and courier.position, with a few meters of margin. In shot 4 the
aim point should travel along with the letter before including the desk in the
final composition. Raise weak blue ambient to a neutral-white fill near 0.7.
Return exact edits for initial viewport, ambient and camera framing only. Keep
the courier visually readable from wide opening to final. Up to four edits.""",
    },
    "16": {
        "windows": [(240, 263), (326, 365), (392, 402), (522, 567), (578, 632)],
        "issue": """The last episode already has a complete 3D ship and clerk, but the
actual 4.5-second cut is all black and the pov at 12 seconds intersects the
ship, concealing the payoff. The ship is on positive z (50 toward 6) and the tiny
booth is (0,-4,5), with the clerk at y+2. Redesign only the four camera shots.
Wide opening should show ship and station along that axis from a high offset.
Tracking shot should place camera relative to actual shipPos, not old z=18–25
while ship remains behind camera. For final, camera must be off-axis around
x 4–6, y 0–2, z 10–13, visibly outside both moving ship and station walls, looking
toward (0,-2,5) and framing clerk, stamp and tiny counter. Use actual object
positions and no new assets. Keep camera cuts, all geometry, sound and motion.
Return exact single replacement for the whole existing camera shot block.""",
    },
    "04": {
        "windows": [(38, 60), (145, 180), (247, 293)],
        "issue": """The revised geometry is already detailed and works, but the actual
gameplay frame is still nearly black: the existing 0.4 ambient is a very dark
blue and the 0.3 directional is equally dim, making the warm moth invisible.
Return small exact replacements to neutral pale ambient near 1.05, a cool-pale
directional around 1.0, ACES exposure near 1.3, and slightly lifted navy fog
and background. The moth and lampshades should stand out at the normal chase
camera and the existing light triangles will still warn of danger. Preserve
geometry, HUD, motion, hitbox logic, start/restart, and colors of warning glows.
Edit lighting and exposure only. Do not return a rewritten document.""",
    },
    "30": {
        "windows": [(319, 342), (419, 453)],
        "issue": """Chromium throws Cannot read properties of undefined (reading absorbed)
in the orbit invoice particle loop. Its expression document.userData.absorbed
mistakenly reads from the browser DOM document. Use the corresponding actual
paper-object from the documents array for each particle, with safe indexing.
Make pTime consistent across frames for each particle to avoid random frame-to-frame
starts. Preserve the terminal, satellite, invoice meter, cut timing and sound.
Return a narrow exact replacement for the two buggy particle lines.""",
    },
    "32": {
        "windows": [(171, 192), (294, 319)],
        "issue": """Chrome's real screenshot shows just ticks, numbers and the center cap.
All three analog hand Groups have a non-default transform-origin presentation
attribute as well as an explicit rotation center in their SVG rotate(angle cx cy).
The computed SVG matrices rotate around twice the intended coordinate, moving
the hands outside the dial clip. Fix each hand by using a single unambiguous
SVG rotation about (140,140), keeping the existing group geometry and three hands.
Preserve the working digital clock, timer and stopwatch. Return small exact edits.""",
    },
    "17": {
        "windows": [(72, 81)],
        "issue": """The teapot is exported but not attached to the live scene. The entire
document contains no scene.add(exportRoot). Add exactly one scene.add(exportRoot)
immediately after the line assigning exportRoot.name. The source excerpt has that
line. Return exactly one JSON edit, with that line as old and the same line plus
the scene attachment as new. Do not change camera, materials, or lighting.""",
    },
    "05": {
        "windows": [(168, 196), (250, 277), (340, 407), (475, 488)],
        "issue": """The PS1 port renders but its map's main landmark is misplaced. The sushi
restaurant Group uses (0,-8,0), putting the entire building below the ground
instead of at the stamp's z=-8. Fix its intended group coordinates. The sign
faces toward the start at z=8. Initial heading should send forward movement into
the town toward decreasing z. The chase-camera x/z follow offset currently puts
the camera on the forward side. Make it follow behind the player, and aim at a
spot slightly forward of the player so the storefronts and route are visible on
first opening. Preserve the three stamps, maps, lighting, controls and gameplay.
Use up to five small exact edits, including matching heading on restart.""",
    },
    "03": {
        "windows": [(524, 573)],
        "issue": """The running game throws pz is not defined each frame. updatePlayer has a
no-op crossing block with an out-of-scope pz. Eliminate that broken no-op so the
function can finish and the main loop's existing checkCrossing() call can run normally.
The main loop already calls checkCrossing, so do not add a second call.
Preserve player input, score and game art. Return the smallest exact edit.""",
    },
    "27": {
        "windows": [(55, 90), (567, 593)],
        "issue": """At 0–3 seconds, the camera incorrectly assigns the cosine orbit value
to look-target tz and then resets tz to zero, so cz is undefined. Assign it to cz.
The rest of the rendered engineering demo is nearly black. Raise ambient from
dark blue to a neutral pale slate and brighten its fill to help readable metal
silhouettes without washing out the existing HUD or title. Preserve the appliance,
cuts, captions, animation and cues. Change only the buggy orbit line and lights.""",
    },
    "10": {
        "windows": [(17, 35), (239, 257), (440, 480)],
        "issue": """The actual encoded elevator jacket shot reads as a black rectangle from
start to 8 s. Its ambient is extremely dim and the single live fixture never lights
the front panel clearly. Give the panel a visible soft neutral fill, with an ambient
light around 0.8 using a pale neutral slate color and moderate exposure near 1.1.
Keep the horror timing, shadows, flicker, sign, doors, geometry and sounds. Edit
only ambient light and exposure. Return small exact replacements.""",
    },
    "14": {
        "windows": [(194, 238), (530, 549)],
        "issue": """The capture crashes at 12.5 seconds because the giant stamp branch
assigns const sw=createShockwave(1,0.3,-5) and reads sw.userData. The current
createShockwave already constructs, adds and stores its THREE.Group but returns
undefined. Add the missing return of the created group. Preserve all geometry,
lights, cuts, caller ordering and animated timing. One small exact edit only.""",
    },
    "07": {
        "windows": [(444, 460), (582, 602), (628, 653)],
        "issue": """At first spawn and on reset, the chase camera lerps from a position on
the other side of the teacup and passes through the mesh. A fresh no-input
screenshot 450ms after Start is filled entirely by a single bowl polygon.
Add an optional snap flag to updateCamera to place camera.position directly at
targetPos for the first render and immediately after resetting position/heading.
Set reasonable framing for first view, with the vessel occupying about one third
of the frame and readable kelp and cliff ahead; during normal following keep
the present smoothing. Retain the corrected initial heading and all gameplay,
mesh and lighting details. Return exact replacements for the camera issue only.""",
    },
    "31": {
        "windows": [(24, 50), (490, 537), (560, 585)],
        "issue": """The exported mesh is intact, but the initial image is near-black and the
Himeji roof is cut off above the top of the viewport. Keep the Christmas architectural
design, three layers, colors, geometry and export exactly as authored. Adjust only the
viewer. Once exportRoot is added, fit the initial view with a THREE.Box3 bounding
sphere, using the narrower horizontal/vertical field of view for margin. Position
the camera and OrbitControls target around the center and sufficient distance.
Do not move the artwork itself. Use a neutral white ambient or hemisphere fill
and brighter directional key and cool rim lighting so the white roofs, inverted
pyramid faces and detailed dark stone walls are distinguishable. Preserve lights
on the actual model and the midnight environment. A typical output should have
ample breathing room on all sides and retain the existing explode slider.""",
    },
}

def model_edits(pid, source, review):
    lines=source.splitlines()
    blocks=["\n".join(lines[start-1:end]) for start,end in review["windows"]]
    prompt="""Your model exists and must only receive a small quality repair. Return JSON
array with objects {"old":"exact contiguous old code from one of the source excerpts",
"new":"complete replacement code"}. Use 1–6 concise edits. Literal whitespace and
case in old strings must match exactly and each old string must occur once. To
insert, use a uniquely occurring existing line as old and repeat it plus the new
lines in new. Do not rewrite the rest. Do not return one entire HTML document.
Technical review: """ + review["issue"] + "\nSource excerpts:\n" + json.dumps(blocks,ensure_ascii=False)
    content, receipt=ask([{"role":"system","content":SYSTEM},{"role":"user","content":prompt}],pid+"-camera",3200)
    parser=json.JSONDecoder()
    plan=None
    for index,char in enumerate(content):
        if char not in "[{":
            continue
        try:
            candidate,_=parser.raw_decode(content[index:])
        except json.JSONDecodeError:
            continue
        if isinstance(candidate,dict) and set(candidate)=={"old","new"} and plan is None:
            plan=[candidate]
        if isinstance(candidate,list) and candidate and all(isinstance(p,dict) and set(p)=={"old","new"} for p in candidate):
            plan=candidate
    if not plan or len(plan)>6:
        raise ValueError("The Qwen4 camera patch did not match its JSON contract")
    for edit in plan:
        if not edit["old"] or source.count(edit["old"])!=1:
            raise ValueError("Qwen4 camera patch anchor was not unique")
        source=source.replace(edit["old"],edit["new"],1)
    return source,receipt

def main():
    import sys
    jobs=read_jobs()
    for pid in sys.argv[1:]:
        _,_,slug,_,_,_=jobs[pid]
        path=ROOT/f"{pid}-{slug}"/"source.html"
        source=path.read_text(encoding="utf-8")
        result,receipt=model_edits(pid,source,REVIEW[pid])
        temporary=path.with_suffix(".new")
        temporary.write_text(result,encoding="utf-8")
        temporary.replace(path)
        (WORK/f"{pid}-camera-result.json").write_text(json.dumps(receipt,ensure_ascii=False),encoding="utf-8")
        print("Camera patch generated and applied by Qwen4",pid,flush=True)

if __name__=="__main__":
    main()
