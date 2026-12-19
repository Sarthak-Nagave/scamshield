"""BACKUP PLAN: fine-tune ScamShield on your own NVIDIA GPU with QLoRA.

Use this if Adaption cannot export weights in time. The training DATA should still come from
Adaption (Invent / Forge / Blueprint / Expand), so the submission still uses the platform.

  pip install -r requirements.txt
  python train/prepare_dataset.py data/adaption_dataset.jsonl --add-seeds
  python train/train_lora.py --epochs 2          # --base defaults to BASE_MODEL in scamshield_common.py
  python train/merge_lora.py

VRAM guide (4-bit QLoRA, seq len 768, batch 4 via grad accumulation):
  6 GB  -> Qwen2.5-1.5B-Instruct          (~25-40 min for 3k rows, 2 epochs)
  8 GB  -> Qwen2.5-3B-Instruct  or Llama-3.2-3B-Instruct
  12 GB+ -> up to 7B/8B models
Only the assistant reply is trained on (prompt tokens are masked).
"""
import argparse, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(ROOT))
from scamshield_common import BASE_MODEL, load_model, chat_template  # noqa: E402  (set the base model there)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=BASE_MODEL)
    ap.add_argument("--train", default=str(ROOT / "data/train.jsonl"))
    ap.add_argument("--val", default=str(ROOT / "data/val.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "outputs/scamshield-lora"))
    ap.add_argument("--epochs", type=float, default=2)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--max-len", type=int, default=768)
    ap.add_argument("--batch", type=int, default=1)
    ap.add_argument("--grad-accum", type=int, default=4)
    ap.add_argument("--lora-r", type=int, default=16)
    ap.add_argument("--no-4bit", action="store_true", help="train in bf16 instead (needs more VRAM)")
    a = ap.parse_args()

    import torch
    from datasets import Dataset
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    from transformers import (AutoTokenizer, BitsAndBytesConfig,
                              DataCollatorForSeq2Seq, Trainer, TrainingArguments)

    tok = AutoTokenizer.from_pretrained(a.base)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token

    def encode(row):
        msgs = row["messages"]
        prompt = chat_template(tok, msgs[:-1], tokenize=False)  # same prompt as eval/demo (thinking off)
        full = prompt + msgs[-1]["content"] + tok.eos_token
        p_ids = tok(prompt, add_special_tokens=False)["input_ids"]
        f_ids = tok(full, add_special_tokens=False)["input_ids"][: a.max_len]
        labels = [-100] * min(len(p_ids), len(f_ids)) + f_ids[len(p_ids):]
        return {"input_ids": f_ids, "attention_mask": [1] * len(f_ids), "labels": labels[: len(f_ids)]}

    def load(path):
        rows = [json.loads(l) for l in pathlib.Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]
        return Dataset.from_list([{"messages": r["messages"]} for r in rows]).map(encode, remove_columns=["messages"])

    train_ds, val_ds = load(a.train), load(a.val)
    print(f"train rows: {len(train_ds)}  val rows: {len(val_ds)}")

    cuda = torch.cuda.is_available()
    if not cuda:
        print("WARNING: no CUDA GPU found - training on CPU will be extremely slow.")
    bf16 = cuda and torch.cuda.is_bf16_supported()
    kw = {"dtype": torch.bfloat16 if bf16 else (torch.float16 if cuda else torch.float32), "device_map": "auto"}
    if not a.no_4bit:
        kw["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=torch.bfloat16 if bf16 else torch.float16)
    model, _ = load_model(a.base, **kw)
    if not a.no_4bit:
        model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)
    model = get_peft_model(model, LoraConfig(
        r=a.lora_r, lora_alpha=2 * a.lora_r, lora_dropout=0.05, task_type="CAUSAL_LM",
        # q/k/v/o_proj: full-attention layers; in_proj_qkv/in_proj_z/out_proj: Qwen3.5 linear-attention layers
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj",
                        "in_proj_qkv", "in_proj_z", "out_proj"]))
    model.print_trainable_parameters()

    import inspect
    targs = dict(
        output_dir=a.out, num_train_epochs=a.epochs, learning_rate=a.lr,
        per_device_train_batch_size=a.batch, per_device_eval_batch_size=a.batch,
        gradient_accumulation_steps=a.grad_accum, lr_scheduler_type="cosine",
        logging_steps=10, eval_strategy="epoch", save_strategy="epoch", save_total_limit=1,
        bf16=bf16, fp16=cuda and not bf16, gradient_checkpointing=True, report_to="none",
        optim="paged_adamw_8bit" if not a.no_4bit else "adamw_torch")
    params = inspect.signature(TrainingArguments.__init__).parameters
    steps = max(1, int(len(train_ds) * a.epochs / (a.batch * a.grad_accum)))
    if "warmup_ratio" in params:
        targs["warmup_ratio"] = 0.05
    else:
        targs["warmup_steps"] = max(1, int(0.05 * steps))
    if "eval_strategy" not in params:          # very old transformers
        targs["evaluation_strategy"] = targs.pop("eval_strategy")
    args = TrainingArguments(**targs)
    Trainer(model=model, args=args, train_dataset=train_ds, eval_dataset=val_ds,
            data_collator=DataCollatorForSeq2Seq(tok, padding=True, label_pad_token_id=-100)).train()
    model.save_pretrained(a.out); tok.save_pretrained(a.out)
    print(f"LoRA adapter saved -> {a.out}\nNext: python train/merge_lora.py --base {a.base}")


if __name__ == "__main__":
    main()
