"""Run only the image prompts authored by the Qwen4 worker through MOSS-Image."""
import argparse
import json
from pathlib import Path
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request

WORK = Path(__file__).resolve().parent
ROOT = WORK.parent
MOSS_MODEL = "moss_image_sft_int8_convrot.safetensors"
REMOTE_CALL = """import sys, urllib.request
verb, url = sys.argv[1:]
data = sys.stdin.buffer.read() if verb == 'POST' else None
q = urllib.request.Request(url, data=data, headers={'Content-Type':'application/json'})
try:
    with urllib.request.urlopen(q,timeout=35) as r:
        sys.stdout.buffer.write(r.read())
except urllib.error.HTTPError as e:
    import urllib.error
    sys.stderr.buffer.write(e.read()[:1200])
    sys.exit(2)
""".replace("import sys, urllib.request", "import sys, urllib.request, urllib.error")

def api(host, method, route, data=None):
    url = "http://127.0.0.1:18188" + route
    body = json.dumps(data, ensure_ascii=False).encode() if data is not None else None
    if host == "dgx":
        import shlex
        cmd = "python3 -c " + shlex.quote(REMOTE_CALL) + " " + shlex.quote(method) + " " + shlex.quote(url)
        result = subprocess.run(["ssh","-o","BatchMode=yes","-o","ConnectTimeout=8","dgx-spark",cmd],
                                input=body, capture_output=True, timeout=45)
        if result.returncode:
            raise RuntimeError(result.stderr.decode(errors="replace")[-1100:])
        return result.stdout
    request = urllib.request.Request(url, data=body, headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(request,timeout=35) as response:
        return response.read()

def graph(caption, seed, prefix, steps, width, height, text_device):
    return {
        "1":{"class_type":"UNETLoader","inputs":{"unet_name":MOSS_MODEL,"weight_dtype":"default"}},
        "2":{"class_type":"CLIPLoader","inputs":{"clip_name":"qwen3.5_9b_w4a8_gptq.safetensors","type":"moss_image","device":text_device}},
        "3":{"class_type":"VAELoader","inputs":{"vae_name":"flux2-vae_small.safetensors"}},
        "4":{"class_type":"CLIPTextEncode","inputs":{"clip":["2",0],"text":caption}},
        "5":{"class_type":"CLIPTextEncode","inputs":{"clip":["2",0],"text":""}},
        "6":{"class_type":"EmptyFlux2LatentImage","inputs":{"width":width,"height":height,"batch_size":1}},
        "7":{"class_type":"KSampler","inputs":{"model":["1",0],"positive":["4",0],"negative":["5",0],"latent_image":["6",0],
              "seed":seed,"steps":steps,"cfg":3.0,"sampler_name":"euler","scheduler":"simple","denoise":1.0}},
        "8":{"class_type":"VAEDecode","inputs":{"samples":["7",0],"vae":["3",0]}},
        "9":{"class_type":"SaveImage","inputs":{"images":["8",0],"filename_prefix":prefix}},
    }

def render(host, job, steps, christmas, width, height, text_device):
    pid, slug, title, _ = job
    folder = ROOT / f"{pid}-{slug}"
    prompt_file = folder / "caption.json"
    target = folder / "artwork.png"
    receipt = WORK / f"{pid}-verified.json"
    if receipt.exists() and target.exists():
        if not christmas or json.loads(receipt.read_text(encoding="utf-8")).get("edition") == "christmas":
            return
    for _ in range(240):
        authored = WORK / f"{pid}-christmas-result.json"
        if prompt_file.exists() and (not christmas or authored.exists()):
            break
        time.sleep(5)
    else:
        raise RuntimeError(f"Qwen4 caption missing for {pid}")
    caption = json.loads(prompt_file.read_text(encoding="utf-8"))["caption"]
    prompt = graph(caption, 940000 + int(pid), "showcase/" + slug, steps, width, height, text_device)
    client = "qwen4-showcase-moss-" + pid
    (WORK / f"{pid}-moss-graph.json").write_text(
        json.dumps(prompt, ensure_ascii=False, indent=2),encoding="utf-8")
    submitted = json.loads(api(host, "POST", "/prompt", {"prompt":prompt,"client_id":client}))
    identifier = submitted["prompt_id"]
    print("Submitted MOSS", pid, identifier, flush=True)
    for _ in range(360):
        time.sleep(5)
        records = json.loads(api(host, "GET", "/history/" + identifier))
        if identifier not in records:
            continue
        record = records[identifier]
        (WORK / f"{pid}-moss-result.json").write_text(
            json.dumps(record,ensure_ascii=False,indent=2),encoding="utf-8")
        if record.get("status",{}).get("status_str") != "success":
            raise RuntimeError(json.dumps(record.get("status",{}),ensure_ascii=False)[-1400:])
        asset = record["outputs"]["9"]["images"][0]
        data = api(host, "GET", "/view?" + urllib.parse.urlencode(asset))
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            raise RuntimeError("MOSS output is not PNG data")
        target.write_bytes(data)
        receipt.write_text(json.dumps({"id":pid,"title":title,"kind":"art","folder":folder.name,
            "model":MOSS_MODEL,"edition":"christmas" if christmas else None,
            "files":["artwork.png","caption.json"]},ensure_ascii=False),encoding="utf-8")
        print("Verified MOSS",pid,len(data),flush=True)
        return
    raise RuntimeError("Timed out waiting for MOSS")

def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("ids", nargs="*")
    cli.add_argument("--host", choices=["dgx","windows"], default="dgx")
    cli.add_argument("--steps", type=int, default=24)
    cli.add_argument("--width", type=int, default=768)
    cli.add_argument("--height", type=int, default=512)
    cli.add_argument("--gpu-text", action="store_true")
    cli.add_argument("--christmas", action="store_true")
    args = cli.parse_args()
    if min(args.width,args.height)<16 or args.width%16 or args.height%16:
        raise SystemExit("MOSS dimensions must be positive multiples of 16")
    slots = json.loads((WORK/"slots.json").read_text(encoding="utf-8"))["art"]
    for job in slots:
        if job[0] != "26" and (not args.ids or job[0] in args.ids):
            text_device = "default" if args.gpu_text else "cpu"
            render(args.host, job, args.steps, args.christmas, args.width, args.height, text_device)

if __name__ == "__main__":
    main()
