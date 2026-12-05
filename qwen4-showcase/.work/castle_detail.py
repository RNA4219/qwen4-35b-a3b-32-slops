"""Ask the Qwen4 worker to build the three detailed castle layers separately."""
import json
import re
from pathlib import Path
from generate import ask, WORK, ROOT, SYSTEM

STAGING = WORK / "castle-detail"
STAGING.mkdir(exist_ok=True)
TARGET = ROOT / "31-cachtice-pyramid-himeji" / "source.html"
COMMON = """You are building an original architectural Christmas diorama in Three.js.
Use your own geometry and independent historical inspiration. User demands a high
level of fine physical detail observable in close-up, among other things distinctive
architectural outlines, modeled surface details and intentional construction.
Coordinates are Y-up. Three layers share X=Z=0. The bottom castle spans about
18 by 18, y=0..7.8. The pyramid apex is embedded in the castle at y=6.4 and
flares out to a broad square at y=16.0, up to 13.8 by 13.8. Himeji's base rests
on that flat square and tops out around y=28.0. Viewer implementations do not
change these dimensions. Dark backdrop needs brighter, textured geometry.
Use beautiful warm cream, cool slate and restrained jewel lights. Make named
groups and editable non-instanced meshes that serialize in standard binary glTF.
Shared geometry and materials for repeated parts are good. Keep each layer
below about 1400 scene nodes so the offline viewer stays usable.
Do not introduce external imports, downloads, copyrighted game assets, file APIs,
or code that acts outside the art. No quotes from the game. Christmas is exclusive
to this castle exhibit, and within it celebrate through real models and lights."""

PARTS = [
    (
      "01-base", "buildCachtice", "Cachtice",
      """Function buildCachtice(THREE) returns an assembled group with name 'Cachtice'.
Its source references the real Čachtice Castle ruins, independent heritage-inspired
interpretation (https://visit.trencin.sk/en/cachtice-castle/). Build a rugged
multi-faceted hillside and narrow stone path up the irregular curtain wall.
Include asymmetric collapsed ramparts, corners with visible old cream-brown
brick/stone courses and warm lichen, a clearly horseshoe-shaped medieval tower
remnant, a chapel window and an arched medieval gateway the viewer can inspect
from the side. Model stones in courses with joins and recessed mortar instead
of painting the outline as boxes. Vary block sizes and color at each level.
Provide snowy caps in crevices, fine icicles and drifts without covering the
stonework. Add several detailed small fir trees with ornaments and lamp posts
that guide the viewer's gaze. Each glowing point should have a physically visible
glass/metal rim or candle housing, using emissive materials. Tiny sill and wooden
gateway details should be clear on close-up. The rocks, paths, stone group and
trees must meet the ground. Do not place Himeji or the pyramid inside this layer."""
    ),
    (
      "02-pyramid", "buildInvertedPyramid", "Inverted Pyramid",
      """Function buildInvertedPyramid(THREE) returns group 'Inverted Pyramid'. It must
be physically recognizable as a square Egyptian pyramid turned upside down:
apex at y=6.4, four visibly planar sloping faces that spread toward y=16.0,
and a broad stone square plateau above that actually supports the Himeji keep.
Make dozens of overlapping horizontal courses of warm limestone beveled blocks
on all four triangular planes, maintaining correct orientation and face normals.
Use genuine fine architectural geometric detail: thin joints, coarse variation,
small chipping, a few subtle carved bands or relief motifs of your design, gilded
cap/edge piping that makes the outline readable. Provide a stone causeway on the
top plateau. Real red/orange festive lantern strings should drape along some edges
with lamps attached to a hanging dark wire instead of floating. Fine frost and
tiny crystals around the ledge. Don't obscure silhouette with excessive lights.
No additional buildings. The lower point must join the Čachtice ruin below."""
    ),
    (
      "03-himeji", "buildHimeji", "Himeji",
      """Function buildHimeji(THREE) returns group 'Himeji'. Stand it on the y=16.0
pyramid plateau using a steep, herringbone-jointed stone plinth. Reference
Himeji City's historical architecture (https://www.city.himeji.lg.jp/castle/0000007746.html
and https://www.city.himeji.lg.jp/kanko/0000001674.html), with white plaster walls,
five visibly shrinking overlapping roof tiers of the large keep, gently swooping
eaves, both triangular and curved secondary gables constructed in actual geometry,
raised ceramic ridgelines and gold-gray ridge ornaments, tightly spaced roof tiles
that read as ridged strips, white plaster edges, dark wood lattices and visible window
recesses. Vary tier dimensions so it reads unmistakably as a Japanese castle rather
than a stack of toy blocks. Include smaller keeps connected by low roofed corridors
and a gate. Turn the eave corners upward and distinguish overhangs from flat snow.
Add restrained small snow accents and a few chains of warm window lights and
Christmas decorations integrated in the courtyard and along eaves. Keep windows
readable and expose mechanical detail in close-up. Preserve a realistic visual
separation between main keep, roofs and corridors. Put primary main roof peak near y=28."""
    ),
]

def code_block(source, marker):
    if marker in source and "<html" not in source.lower():
        fenced = re.findall(r"\x60{3}(?:javascript|js)?\s*([\s\S]*?)\x60{3}", source, re.I)
        if fenced:
            match=next((item for item in reversed(fenced) if marker in item),None)
            if match:
                return match.strip()
        if source.strip().startswith("function "):
            return source.strip()
    raise RuntimeError(f"Qwen4 response did not provide {marker}")

def build_part(part):
    filename,name,group,direction=part
    dest=STAGING/(filename+".js")
    if dest.exists():
        return dest.read_text(encoding="utf-8")
    source,receipt=ask(
      [{"role":"system","content":SYSTEM},
       {"role":"user","content":COMMON+"\n"+direction+
        "\nReturn ONLY JavaScript beginning with function "+name+"(THREE). All helpers must be inside that function. Use 5000–7300 tokens if helpful for fine details and keep it syntactically complete. Your function will run as part of a larger offline viewer with its own camera."}],
      "castle-detail-"+filename,9300
    )
    result=code_block(source,"function "+name+"(")
    dest.write_text(result,encoding="utf-8")
    (STAGING/(filename+".json")).write_text(json.dumps(receipt,ensure_ascii=False),encoding="utf-8")
    print("Qwen4 authored detail module",group,receipt["usage"],flush=True)
    return result

def viewer():
    file=STAGING/"viewer.html"
    duplicate_pattern=r"\b(?:function\s+|(?:const|let|var)\s+)(?:buildCachtice|buildInvertedPyramid|buildHimeji)\b"
    if file.exists():
        cached=file.read_text(encoding="utf-8")
        if not re.search(duplicate_pattern,cached):
            return cached
    prompt="""Author an original, genuinely finished offline HTML museum diorama viewer.
Use title 「チェイテピラミッド姫路城｜聖夜の三層城」, Japanese labels, a restrained warm-cream and
navy identity, atmospheric snowy backdrop and readable scene. This 3D object is
an original architectural interpretation with three separately authored detailed
geometry modules. Each expects THREE and returns a group in place at the same world
origin. Put exactly one literal line for each marker in your single inline module,
before using the functions:
__CACTICE_MODULE__
__PYRAMID_MODULE__
__HIMEJI_MODULE__
Then call buildCachtice(THREE), buildInvertedPyramid(THREE), and buildHimeji(THREE)
and add all three to a named exportRoot. Do not declare these functions, even as
preview, fallback, placeholder, or example functions. Their actual complete source
will replace the marker lines and declaring them again will break the sculpture.
Do not add geometry beyond the Three.js viewer, snow, and subtle terrain support.
The backdrop ground (if any) should be muted dark slate and should remain below
every architectural group at y=-1, without occluding plinth or buildings. Restrict
its visible area, so the top of the actual exhibit is the focus.
Use locally bundled bare 'three', OrbitControls and GLTFExporter imports.
Create an optional visible nighttime snow system outside exportRoot. Bright
neutral AmbientLight around .6 and warm-white luminous directional key around 2.0
plus gentle blue rim, letting stone variations, dark roofs and white plaster all be
visible. Keep dark night surroundings but show the snowy structure like a well-lit
architectural miniature. Use shadows and if useful textured unobtrusive floor.
Use a properly fit camera in initial view. The three vertically stacked buildings
must fill about 70–82% of screen HEIGHT without cut-off. Use an angled bounding-box
projection based on only the architectural groups and aspect ratio to derive
perspective distance. Use a slight three-quarter angle with moderate elevation so
both pyramid and Himeji are visible, and robust portrait/mobile fit. In bounding
projection, after subtracting center, distances satisfy camera-direction depth
plus absolute camera-x/tan horizontal FOV or absolute camera-y/tan vertical FOV
for every bounding corner. Then add moderate margin. Don't fit an oversized
empty ground, orbiting snow volume or shadow plane. Provide useful visible
focus mode buttons for 全景, チェイテ城, 逆ピラミッド, 姫路城, with logical focus and comfort.
Include an optional explode slider that separates the three actual towers while
letting the viewer zoom/camera home. Retain a functional orbit and zoom via
OrbitControls. Define window.__showcaseFocus with arguments 'all','cachtice',
'pyramid','himeji' that calls the exact focus function. Define an async function
window.__showcaseGLB returning the ArrayBuffer from GLTFExporter.parseAsync for
exportRoot with binary true. Set the groups to assembled position during export
and restore their currently inspected positions afterward. Avoid mutating the
actual model while fitting except what is required for explode.
Use static or moving snow where it suits, neutral terrain lighting, and button
legibility. Everything must function offline. Return full HTML only, in 3500–
5700 tokens. This task is to write the viewer and lighting, not the three models."""
    content, receipt=ask([{"role":"system","content":SYSTEM},{"role":"user","content":prompt}],
                         "castle-detail-viewer-checked",8000)
    matches=list(re.finditer(r"(?:<!doctype\s+html[^>]*>\s*)?<html\b[\s\S]*?</html\s*>",content,re.I))
    if not matches:
        raise RuntimeError("Qwen4 viewer is incomplete")
    content=matches[-1][0]
    markers=["__CACTICE_MODULE__","__PYRAMID_MODULE__","__HIMEJI_MODULE__"]
    if not all(content.count(marker)==1 for marker in markers):
        raise RuntimeError("Qwen4 viewer module insertion contract was not correct")
    if re.search(duplicate_pattern,content):
        raise RuntimeError("Qwen4 viewer contained stand-in definitions instead of linking the detailed models")
    file.write_text(content,encoding="utf-8")
    (STAGING/"viewer.json").write_text(json.dumps(receipt,ensure_ascii=False),encoding="utf-8")
    print("Qwen4 authored the winter exhibition viewer",receipt["usage"],flush=True)
    return content

def main():
    parts = [build_part(part) for part in PARTS]
    html = viewer()
    for marker,source in zip(("__CACTICE_MODULE__","__PYRAMID_MODULE__","__HIMEJI_MODULE__"),parts):
        html = html.replace(marker,source)
    existing=STAGING/"previous-source.html"
    if not existing.exists():
        existing.write_text(TARGET.read_text(encoding="utf-8"),encoding="utf-8")
    pending=TARGET.with_suffix(".new")
    pending.write_text(html,encoding="utf-8")
    pending.replace(TARGET)
    print("Qwen4 assembled the detailed castle source",len(html),flush=True)

if __name__=="__main__":
    main()
