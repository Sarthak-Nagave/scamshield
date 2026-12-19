"""Merges the LoRA adapter into the base model -> full open weights for Hugging Face / Kaggle.
Usage: python train/merge_lora.py   (--base defaults to BASE_MODEL in scamshield_common.py)
"""
import argparse, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(ROOT))
from scamshield_common import BASE_MODEL  # noqa: E402  (set the base model there)

ap = argparse.ArgumentParser()
ap.add_argument("--base", default=BASE_MODEL)
ap.add_argument("--adapter", default=str(ROOT / "outputs/scamshield-lora"))
ap.add_argument("--out", default=str(ROOT / "outputs/scamshield-merged"))
a = ap.parse_args()

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

base = AutoModelForCausalLM.from_pretrained(a.base, dtype=torch.float16, device_map="cpu", use_kernels=False)
model = PeftModel.from_pretrained(base, a.adapter).merge_and_unload()
model.save_pretrained(a.out, safe_serialization=True)
AutoTokenizer.from_pretrained(a.adapter).save_pretrained(a.out)
print(f"merged model -> {a.out}")
