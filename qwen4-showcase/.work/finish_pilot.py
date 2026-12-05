"""Request the missing tail of Qwen4's truncated pilot from the same model."""
import json
from generate import ask, WORK, ROOT, SYSTEM

raw = (WORK/"01-raw.txt").read_text(encoding="utf-8")
prefix = raw[:raw.rfind("\n")+1]
prompt = """Finish your interrupted output for プリン郵便、落下厳禁.
The prefix already defines game mechanics, markup, canvas art and key handling.
Output ONLY the missing suffix, starting with the next entire JavaScript line
inside function addTouch. Keep all existing identifiers, register buttons using
their existing DOM ids, initialize drawing and schedule requestAnimationFrame,
and close script/body/html. No reprinted prefix. No Markdown fence. The response
will be concatenated directly to the existing source below. Inspect the buttons
and phase conventions in the prefix before continuing. Keep it under 700 tokens.

EXISTING COMPLETE PREFIX:
""" + prefix
tail, receipt = ask([{"role":"system","content":SYSTEM},{"role":"user","content":prompt}],"01-finish",1800)
if "<!doctype" in tail.lower() or "</html>" not in tail.lower():
    raise RuntimeError("Qwen4 did not supply a complete compatible tail")
source = prefix + tail
folder = ROOT / "01-pudding-post"
(folder/"source.html").write_text(source,encoding="utf-8")
(WORK/"01-result.json").write_text(json.dumps(receipt,ensure_ascii=False),encoding="utf-8")
print("Pilot tail from",receipt["model"],"completed")
