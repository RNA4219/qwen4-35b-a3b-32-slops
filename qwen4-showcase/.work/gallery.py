"""Ask Qwen4 for the browsable exhibit and bind real verified artifacts to it."""
import argparse
import base64
import gzip
import json
import os
from shutil import copyfile
import tempfile
from pathlib import Path
import re
from generate import ask, WORK, ROOT, SYSTEM

TEMPLATE = WORK / "gallery-template.html"
SINGLEFILE_TEMPLATE = WORK / "gallery-singlefile-template.html"
MARKER = "__SHOWCASE_CATALOG_JSON__"
PAYLOAD_MARKER = "__SHOWCASE_PAYLOAD_JSON__"
ASSET_ORIGIN_MARKER = "__SHOWCASE_ASSET_ORIGIN__"
PAYLOAD_SCRIPT_RE = re.compile(
    r'(<script\s[^>]*\btype\s*=\s*["\']application/json["\']'
    r'[^>]*\bid\s*=\s*["\']asset-data["\'][^>]*>)'
    r'\s*' + re.escape(PAYLOAD_MARKER) + r'\s*(</script>)',
    re.IGNORECASE,
)
MIME_MAP = {
    ".html": "text/html; charset=utf-8", ".htm": "text/html; charset=utf-8",
    ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".mp4": "video/mp4",
    ".glb": "model/gltf-binary",
}
GZIP_EXTS = {".html", ".htm", ".glb"}
CATEGORIES = {
    "game": "ゲーム", "motion": "短編映像", "space": "3D宇宙オペラ",
    "model": "3Dモデル", "art": "2D・お絵描き", "demo": "デモ映像",
    "app": "実用アプリ",
}

def author(template, christmas):
    prompt = """Build the offline HTML gallery for this 30-work Japanese creative coding show.
Use the show title 「くだらない技術博覧会」 and an editorial exhibition aesthetic.
Finished artifact screenshots and MOSS illustrations carry the visual interest.
Build a strong first view with visible art and useful, functional category tabs,
search if useful, and clear Play / MP4 / GLB / PNG links when present. Use small
concise labels, an all category, navigation back to all, and mobile layouts.
No external files or libraries. Use each work's provided images via relative URLs.
Use this exactly once as JavaScript: const works = __SHOWCASE_CATALOG_JSON__;
The supplied array items have strings id, kind, category, title, href and thumb,
and links (array of objects with label and href). They may have fewer than 30
items while the exhibit is still rendering, so use their real count, no filler
cards, and a visible no-results state. If thumb is present, show it prominently
with object-position chosen for the format. On title/caption copy keep the
emphasis on actual work. The six kinds game, motion, space, model, art, demo
will all have entries. Add a small footer attribution in Japanese for creative
Qwen4-35B-A3B and MOSS-Image, based only on this description. Return one complete
standalone Japanese HTML document without markdown."""
    if christmas:
        prompt += (" This is the Christmas edition of the show. Use the title 「聖夜のくだらない技術博覧会」. "
                   "There are up to 31 works. Let holiday artwork speak through the actual thumbnails. "
                   "Give the gallery a warmly lit winter exhibition personality with tactile typography and "
                   "restrained evergreen, cranberry and amber accents. Keep functional controls clearly readable.")
    source, receipt = ask([{"role":"system","content":SYSTEM},
                          {"role":"user","content":prompt}],"gallery",7500)
    if source.count(MARKER) != 1 or "</html>" not in source.lower():
        raise RuntimeError("Qwen4 gallery did not follow its data contract")
    if re.search(r"<script\b[^>]*\bsrc\s*=|<iframe\b|<object\b|<embed\b",source,re.I):
        raise RuntimeError("Gallery source contains unexpected external execution")
    template.write_text(source,encoding="utf-8")
    (WORK/"gallery-result.json").write_text(json.dumps(receipt,ensure_ascii=False),encoding="utf-8")
    print("Qwen4 authored gallery template",receipt["usage"],flush=True)

def _encode_asset(path):
    """Read *path*, gzip when helpful, and return a base64 payload record."""
    ext = path.suffix.lower()
    mime = MIME_MAP.get(ext)
    if mime is None:
        raise RuntimeError(f"Unknown asset extension {ext!r} for {path}")
    raw = path.read_bytes()
    if ext in GZIP_EXTS:
        gz = gzip.compress(raw, 9, mtime=0)
        if len(gz) < len(raw):
            return {"type": mime, "encoding": "gzip",
                    "data": base64.b64encode(gz).decode("ascii")}
    return {"type": mime, "encoding": "raw",
            "data": base64.b64encode(raw).decode("ascii")}

def publish(template, christmas, web_output=None):
    catalog=[]
    slot_data=json.loads((WORK/"slots.json").read_text(encoding="utf-8"))
    titles={row[0]:row[2] for rows in slot_data.values() for row in rows}
    for receipt in sorted(WORK.glob("[0-9][0-9]-verified.json")):
        item=json.loads(receipt.read_text(encoding="utf-8"))
        if christmas and item.get("edition") != "christmas":
            continue
        folder=ROOT / item["folder"]
        if not folder.is_dir() or not folder.resolve().is_relative_to(ROOT.resolve()):
            raise RuntimeError("Unexpected folder in verification record")
        present=[name for name in item["files"] if (folder/name).is_file()]
        missing=[name for name in item["files"] if not (folder/name).is_file()]
        if missing:
            raise RuntimeError(
                f"Receipt {receipt.name} declares missing files: {missing}")
        thumb=next((name for name in ("artwork.png","preview.jpg") if name in present),"")
        primary=next((name for name in ("index.html","artwork.png","film.mp4","model.glb") if name in present),"")
        if not primary:
            continue
        url=lambda name: item["folder"]+"/"+name
        links=[]
        for name,label in (("index.html","開く"),("film.mp4","MP4"),("model.glb","GLB"),("artwork.png","PNG")):
            if name in present:
                links.append({"label":label,"href":url(name)})
        catalog.append(dict(id=item["id"],kind=item["kind"],category=CATEGORIES[item["kind"]],
                            title=titles[item["id"]],href=url(primary),thumb=url(thumb) if thumb else "",
                            links=links))
    data=json.dumps(catalog,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
    source=template.read_text(encoding="utf-8")
    if christmas:
        # Legacy seasonal path: substitute catalog marker only.
        if source.count(MARKER) != 1:
            raise RuntimeError("Christmas template marker count mismatch")
        (ROOT/"index.html").write_text(source.replace(MARKER,data),encoding="utf-8")
        return len(catalog)
    # Both formats use the same catalog and viewer.
    if source.count(MARKER) != 1:
        raise RuntimeError("Single-file template catalog marker count mismatch")
    if source.count(PAYLOAD_MARKER) != 1:
        raise RuntimeError("Single-file template payload marker count mismatch")
    if not PAYLOAD_SCRIPT_RE.search(source):
        raise RuntimeError(
            "Payload marker is not inside an application/json script#asset-data element")
    # Collect every distinct relative path referenced by catalog entries.
    asset_paths = set()
    for entry in catalog:
        for key in ("href", "thumb"):
            val = entry.get(key, "")
            if val:
                asset_paths.add(val)
        for link in entry.get("links", []):
            href = link.get("href", "")
            if href:
                asset_paths.add(href)
    assets = {}
    for rel in sorted(asset_paths):
        fpath = (ROOT / rel).resolve()
        if not fpath.is_relative_to(ROOT.resolve()):
            raise RuntimeError(f"Asset {rel!r} resolves outside ROOT")
        if not fpath.is_file():
            raise RuntimeError(f"Catalog references missing asset: {rel}")
        assets[rel] = fpath

    if web_output is not None:
        web_output.mkdir(parents=True, exist_ok=True)
        if any(web_output.iterdir()):
            raise RuntimeError(f"Web output directory must be empty: {web_output}")
        for rel, asset in assets.items():
            target = web_output / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            copyfile(asset, target)
        out = source.replace(ASSET_ORIGIN_MARKER, " &#x27;self&#x27;")
        out = out.replace(PAYLOAD_MARKER, "null").replace(MARKER, data)
        (web_output / "index.html").write_text(out, encoding="utf-8")
        return len(catalog)

    # Embed every asset for the standalone offline file.
    payload = {rel: _encode_asset(asset) for rel, asset in assets.items()}
    payload_json = json.dumps(payload, ensure_ascii=False,
                              separators=(",", ":")).replace("<", "\\u003c")
    # Replace payload marker first (inside the script element), then catalog marker.
    out = PAYLOAD_SCRIPT_RE.sub(
        lambda m: m.group(1) + payload_json + m.group(2), source)
    out = out.replace(ASSET_ORIGIN_MARKER, "").replace(MARKER, data)
    # Atomic write to ROOT/index.html.
    fd, tmp = tempfile.mkstemp(dir=str(ROOT), suffix=".tmp")
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(out)
        os.replace(tmp, str(ROOT / "index.html"))
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
    return len(catalog)

if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--publish-only",action="store_true")
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--christmas",action="store_true")
    mode.add_argument("--web-output", type=Path, help="Build a static site into an empty directory")
    args=cli.parse_args()
    template = WORK / "gallery-christmas-template.html" if args.christmas else SINGLEFILE_TEMPLATE
    if args.christmas and not args.publish_only and not template.exists():
        author(template, args.christmas)
    print("Gallery entries",publish(template,args.christmas,args.web_output))
