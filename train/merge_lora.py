"""Merges the LoRA adapter into the base model -> full open weights for Hugging Face / Kaggle.
Usage: python train/merge_lora.py   (--base defaults to BASE_MODEL in scamshield_common.py)
       python train/merge_lora.py --adapter outputs/scamshield-adaption-lora   (Adaption AutoScientist adapter)

The base is loaded with the SAME model class the adapter was trained on, read from the adapter's key names:
  ...model.language_model.layers.N...  -> full vision-language class (Qwen3_5ForConditionalGeneration)
  ...model.layers.N...                 -> text-only CausalLM class (what train/train_lora.py uses)
Otherwise PEFT would find no matching modules and the "merged" model would just be the base model.
"""
import argparse, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(ROOT))
from scamshield_common import BASE_MODEL, load_model  # noqa: E402  (set the base model there)

ap = argparse.ArgumentParser()
ap.add_argument("--base", default=BASE_MODEL)
ap.add_argument("--adapter", default=str(ROOT / "outputs/scamshield-lora"))
ap.add_argument("--out", default=str(ROOT / "outputs/scamshield-merged"))
a = ap.parse_args()

import torch
from peft import PeftModel
from peft.tuners.lora import LoraLayer
from safetensors import safe_open

keys = list(safe_open(str(pathlib.Path(a.adapter) / "adapter_model.safetensors"), "pt").keys())
vlm = any(".language_model." in k for k in keys)
n_expected = len({k.split(".lora_")[0] for k in keys if ".lora_A" in k})
print(f"adapter: {n_expected} LoRA modules, trained on the {'vision-language' if vlm else 'text-only'} model class")

base, _ = load_model(a.base, vlm=vlm, dtype=torch.bfloat16, device_map="cpu", low_cpu_mem_usage=True)
model = PeftModel.from_pretrained(base, a.adapter)
n_found = sum(isinstance(m, LoraLayer) for m in model.modules())
if n_found != n_expected:
    sys.exit(f"ERROR: only {n_found}/{n_expected} LoRA modules matched the base model - wrong model class? Not saving.")

# check that merging really changes the weights
name, lora_mod = next((n, m) for n, m in model.named_modules() if isinstance(m, LoraLayer))
before = lora_mod.base_layer.weight.detach().clone()
model = model.merge_and_unload()
after = model.get_submodule(name.replace("base_model.model.", "", 1)).weight
delta = (after.float() - before.float()).abs().max().item()
print(f"{n_found} LoRA modules merged; max weight change in {name.split('base_model.model.')[-1]}: {delta:.2e}")
if delta == 0:
    sys.exit("ERROR: merge did not change the weights. Not saving.")

model.save_pretrained(a.out, safe_serialization=True)
from transformers import AutoTokenizer
AutoTokenizer.from_pretrained(a.adapter).save_pretrained(a.out)
# keep the image/video processor configs so the release stays a complete vision-language checkpoint
# (copied as files: loading them with AutoProcessor would need torchvision)
import shutil
for f in ["preprocessor_config.json", "processor_config.json", "video_preprocessor_config.json", "chat_template.jinja"]:
    src = pathlib.Path(a.adapter) / f
    if src.exists():
        shutil.copy(src, pathlib.Path(a.out) / f)
print(f"merged model -> {a.out}")
