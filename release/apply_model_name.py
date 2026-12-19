"""Syncs the model name / base model from scamshield_common.py into the Markdown docs.

  1. Edit MODEL_NAME and BASE_MODEL in scamshield_common.py
  2. python release/apply_model_name.py

It replaces the previously applied values (stored in release/applied_model.json) with the new ones in
README.md, release/MODEL_CARD.md, submission/FORM_TEXT.md, submission/LINKEDIN_POST.md and demo/app.py.
Safe to run repeatedly. Remember to check the license line in MODEL_CARD.md if the base model changes.
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from scamshield_common import MODEL_NAME, BASE_MODEL, model_size, model_slug  # noqa: E402

STATE = ROOT / "release/applied_model.json"
DOCS = ["README.md", "release/MODEL_CARD.md", "submission/FORM_TEXT.md", "submission/LINKEDIN_POST.md", "demo/app.py"]


def pairs(old: dict, new: dict) -> list:
    """(old, new) string pairs, most specific first so shorter ones don't clobber longer ones."""
    os_, ns = model_size(old["name"]), model_size(new["name"])
    out = [
        (old["base_model"], new["base_model"]),                                # Qwen/Qwen2.5-1.5B-Instruct
        (old["base_model"].split("/")[-1], new["base_model"].split("/")[-1]),  # Qwen2.5-1.5B-Instruct
        (old["name"], new["name"]),                                            # ScamShield-1.5B
        (model_slug(old["name"]), model_slug(new["name"])),                    # scamshield-1-5b
    ]
    if os_ and ns:
        out += [(f"{os_}-parameter", f"{ns}-parameter"), (f"{os_} parameters", f"{ns} parameters")]
    return [(a, b) for a, b in out if a != b]


def main():
    old = json.loads(STATE.read_text(encoding="utf-8"))
    new = {"name": MODEL_NAME, "base_model": BASE_MODEL}
    todo = pairs(old, new)
    if not todo:
        print(f"Already applied: {MODEL_NAME} (base {BASE_MODEL})")
        return
    for rel in DOCS:
        p = ROOT / rel
        text = p.read_text(encoding="utf-8")
        before = text
        for a, b in todo:
            text = text.replace(a, b)
        if text != before:
            p.write_text(text, encoding="utf-8")
            print(f"updated {rel}")
    STATE.write_text(json.dumps(new, indent=2) + "\n", encoding="utf-8")
    print(f"Applied: {old['name']} -> {MODEL_NAME}, base {old['base_model']} -> {BASE_MODEL}")


if __name__ == "__main__":
    main()
