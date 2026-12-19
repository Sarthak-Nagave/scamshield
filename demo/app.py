"""ScamShield live demo (Gradio). Runs on your GPU, and can also be deployed as a Hugging Face Space.

  python demo/app.py --model outputs/scamshield-merged        # local folder
  python demo/app.py --model YOUR_HF_USERNAME/ScamShield-1.5B  # from the Hub
Then open http://127.0.0.1:7860 and record a 30-60 s screen video for LinkedIn.
"""
import argparse, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from scamshield_common import SYSTEM_PROMPT, SCAM_TYPES, parse  # noqa: E402

EXAMPLES = [
    "Dear customer, your KYC is pending. Your account will be blocked in 2 hours. Share the OTP sent to you with our executive to avoid suspension.",
    "मैं दिल्ली पुलिस से बोल रहा हूँ। आपके नाम पर गैरकानूनी पार्सल पकड़ा गया है। आप डिजिटल अरेस्ट में हैं, कॉल मत काटिए।",
    "अभिनंदन! तुम्हाला ₹5 लाखांचे बक्षीस लागले आहे. बक्षीस मिळवण्यासाठी ₹4,999 शुल्क भरा.",
    "Hola mamá, cambié de número. ¿Me puedes enviar 300 euros hoy? Es urgente.",
    "Your OTP for login is 551203. Do not share it with anyone.",
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--share", action="store_true", help="public gradio link")
    a = ap.parse_args()

    import gradio as gr
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(a.model)
    model = AutoModelForCausalLM.from_pretrained(a.model, dtype="auto", device_map="auto", use_kernels=False).eval()

    def check(msg):
        if not msg.strip():
            return "", ""
        chat = [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": msg}]
        enc = tok.apply_chat_template(chat, add_generation_prompt=True, return_tensors="pt", return_dict=True).to(model.device)
        with torch.no_grad():
            out = model.generate(**enc, max_new_tokens=256, do_sample=False, pad_token_id=tok.pad_token_id or tok.eos_token_id)
        ans = tok.decode(out[0, enc["input_ids"].shape[1]:], skip_special_tokens=True).strip()
        p = parse(ans)
        if p["verdict"] == "SCAM":
            badge = f"## 🚨 SCAM — {SCAM_TYPES.get(p['type'], p['type'])}"
        elif p["verdict"] == "SAFE":
            badge = "## ✅ Looks SAFE"
        else:
            badge = "## ⚠️ Unsure — verify through the official channel"
        return badge, ans

    with gr.Blocks(title="ScamShield") as ui:
        gr.Markdown("# 🛡️ ScamShield\nPaste any SMS, WhatsApp, email or call script, in any language. "
                    "ScamShield tells you whether it is a scam, why, and what to do.")
        inp = gr.Textbox(lines=5, label="Message")
        btn = gr.Button("Check message", variant="primary")
        badge = gr.Markdown()
        out = gr.Textbox(lines=8, label="ScamShield analysis")
        gr.Examples(EXAMPLES, inp)
        btn.click(check, inp, [badge, out])
        gr.Markdown("India: report cyber fraud at **1930** or **cybercrime.gov.in**. "
                    "ScamShield is an aid, not a guarantee — always verify through official channels.")
    ui.launch(share=a.share)


if __name__ == "__main__":
    main()
