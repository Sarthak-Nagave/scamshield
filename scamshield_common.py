"""Shared definitions for ScamShield: system prompt, label taxonomy, output parser, language check.
Used by eval/, train/ and demo/ so every part of the project speaks the same format."""
import re

# ---- release settings: the ONE place to set the model name and base model ----
# After changing these, run:  python release/apply_model_name.py   (updates README, model card, submission texts)
# publish.py, train_lora.py and merge_lora.py read them directly.
MODEL_NAME = "ScamShield-2B"
BASE_MODEL = "Qwen/Qwen3.5-2B"


def model_size(name: str = MODEL_NAME) -> str:
    """'ScamShield-0.5B' -> '0.5B'"""
    m = re.search(r"(\d+(?:\.\d+)?B)$", name)
    return m.group(1) if m else ""


def model_slug(name: str = MODEL_NAME) -> str:
    """Kaggle-style slug: 'ScamShield-0.5B' -> 'scamshield-0-5b'"""
    return name.lower().replace(".", "-")


# ---- model loading (text-only chat), shared by eval/, train/ and demo/ ----
def load_model(model_id: str, vlm: bool = False, **kw):
    """Returns (model, tokenizer) for text-only chat.

    Qwen3.5 is a vision-language model; AutoModelForCausalLM loads just its text part. If a model has no
    CausalLM mapping, fall back to AutoModelForImageTextToText + AutoProcessor and use its tokenizer.
    vlm=True loads the full vision-language class directly (needed to merge a LoRA adapter that was
    trained on it: its module names are model.language_model.layers.N..., not model.layers.N...)."""
    from transformers import AutoModelForCausalLM, AutoTokenizer
    kw.setdefault("use_kernels", False)  # Hub kernels need Triton, which is not available on Windows
    if not vlm:
        try:
            return AutoModelForCausalLM.from_pretrained(model_id, **kw), AutoTokenizer.from_pretrained(model_id)
        except (ValueError, KeyError) as e:
            print(f"AutoModelForCausalLM failed ({type(e).__name__}: {e}); using AutoModelForImageTextToText")
    from transformers import AutoModelForImageTextToText
    try:  # text-only use needs just the tokenizer (AutoProcessor would also need torchvision for Qwen3.5)
        tok = AutoTokenizer.from_pretrained(model_id)
    except Exception:
        from transformers import AutoProcessor
        proc = AutoProcessor.from_pretrained(model_id)
        tok = getattr(proc, "tokenizer", proc)
    return AutoModelForImageTextToText.from_pretrained(model_id, **kw), tok


def chat_template(tok, chat, **kw):
    """apply_chat_template with thinking mode off (no <think> blocks); templates without it ignore the flag."""
    return tok.apply_chat_template(chat, add_generation_prompt=True, enable_thinking=False, **kw)

SCAM_TYPES = {
    "kyc_otp": "Fake KYC / account-block / OTP or PIN request",
    "digital_arrest": "Fake police, CBI, customs or court threat ('digital arrest')",
    "job_task": "Fake job, part-time 'task', like-and-earn or work-from-home scam",
    "lottery_prize": "Fake lottery, prize, gift or cashback",
    "loan_app": "Instant loan / loan-app harassment or advance-fee loan",
    "courier_customs": "Fake parcel, courier or customs fee",
    "investment_crypto": "Guaranteed-return investment, trading group or crypto scam",
    "family_impersonation": "Impersonating a relative or friend asking for urgent money",
    "phishing_link": "Fake bill, fine, refund or 'account suspended' link",
    "tech_support": "Fake tech support / remote-access app request",
    "none": "Not a scam",
}

SYSTEM_PROMPT = (
    "You are ScamShield, a multilingual assistant that checks messages for scams.\n"
    "Read the message the user pastes and reply in EXACTLY this format:\n"
    "VERDICT: SCAM or SAFE\n"
    "TYPE: one of " + ", ".join(SCAM_TYPES) + "\n"
    "RED FLAGS: 1-3 short bullet points\n"
    "WHAT TO DO: 1-3 short bullet points\n"
    "Keep the words VERDICT, TYPE, RED FLAGS and WHAT TO DO and the label values in English. "
    "Write the bullet points in the same language as the message. "
    "Never ask the user for OTPs, PINs, passwords or card numbers. "
    "In India, tell scam victims to call 1930 or report at cybercrime.gov.in; elsewhere, "
    "advise contacting their bank and the local police cybercrime unit. "
    "Mark ordinary, genuine messages as SAFE with TYPE: none."
)

VERDICT_RE = re.compile(r"verdict\s*[:：]\s*\**\s*(scam|safe)", re.I)
TYPE_RE = re.compile(r"type\s*[:：]\s*\**\s*([a-z_]+)", re.I)


def parse(answer: str) -> dict:
    v = VERDICT_RE.search(answer or "")
    t = TYPE_RE.search(answer or "")
    verdict = v.group(1).upper() if v else None
    typ = t.group(1).lower() if t else None
    if typ not in SCAM_TYPES:
        typ = None
    return {"verdict": verdict, "type": typ}


# ---- lightweight language check for the explanation text ----
STOP = {
    "en": " the you your this and not do is are to it if a an or with of for in on any never only needed ",
    "es": " el la de que no es tu su por para los las con una ",
    "pt": " o a de que não é seu sua para os as com uma você ",
    "fr": " le la les de que ne pas est votre vous pour un une des ",
    "id": " yang dan anda tidak ini untuk dari dengan jangan ke di ",
    "sw": " na ya wa kwa hii hapana usi ni la au kama yako ",
}
HI = ["है", "हैं", "के", "की", "नहीं", "करें", "आप", "यह", "पर", "से"]
MR = ["आहे", "आहेत", "चा", "ची", "नाही", "करा", "तुम्ही", "हा", "हे", "वर", "करू"]


def bullets_text(answer: str) -> str:
    """Text of the RED FLAGS / WHAT TO DO part, without the fixed English keys."""
    lines = []
    for line in (answer or "").splitlines():
        if re.match(r"\W*(verdict|type)\s*[:：]", line, re.I):
            continue
        lines.append(re.sub(r"^\W*(red flags|what to do)\s*[:：]", " ", line, flags=re.I))
    t = "\n".join(lines)
    for lab in ["SCAM", "SAFE", "1930", "cybercrime.gov.in", "OTP", "KYC", "UPI", "PIN"]:
        t = t.replace(lab, " ")
    return t


def detect_lang(text: str) -> str:
    t = bullets_text(text)
    dev = len(re.findall(r"[\u0900-\u097F]", t))
    lat = len(re.findall(r"[A-Za-zÀ-ÿ]", t))
    if dev > 0.3 * max(1, dev + lat):
        hi = sum(t.count(m) for m in HI)
        mr = sum(t.count(m) for m in MR)
        return "mr" if mr > hi else "hi"
    words = " " + re.sub(r"[^a-zà-ÿ]+", " ", t.lower()) + " "
    scores = {lg: sum(words.count(f" {w} ") for w in sw.split()) for lg, sw in STOP.items()}
    return max(scores, key=scores.get) if any(scores.values()) else "unknown"
