"""Publishes ScamShield with open weights to Hugging Face AND Kaggle (both are mandatory).

Before running:
  1. Hugging Face: create a WRITE token at huggingface.co/settings/tokens, then run
       huggingface-cli login            (paste the token when asked)
  2. Kaggle: Settings -> API -> "Create New Token" downloads kaggle.json. Put it in
       Windows: C:\\Users\\<you>\\.kaggle\\kaggle.json     Linux/Mac: ~/.kaggle/kaggle.json
  3. Run evaluation + report first so results/RESULTS.md and results/chart.png exist.

Usage:
  python release/publish.py --model-dir outputs/scamshield-merged \
      --hf-user YOUR_HF_USERNAME --kaggle-user YOUR_KAGGLE_USERNAME
Add --dataset data/train.jsonl to also publish the training data (recommended: judges score dataset quality).
"""
import argparse, pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(ROOT))
from scamshield_common import MODEL_NAME, model_slug  # noqa: E402  (set the name there)


def stage(model_dir: pathlib.Path) -> pathlib.Path:
    """Copies weights + model card + eval files into one folder to upload."""
    out = ROOT / "outputs/release_bundle"
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(model_dir, out)
    ac = out / "adapter_config.json"
    if ac.exists():  # LoRA adapter release: point it at the public base model (Adaption records its internal copy)
        import json, sys
        sys.path.insert(0, str(ROOT))
        from scamshield_common import BASE_MODEL
        cfg = json.loads(ac.read_text(encoding="utf-8"))
        cfg["base_model_name_or_path"] = BASE_MODEL
        ac.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    card = (ROOT / "release/MODEL_CARD.md").read_text(encoding="utf-8")
    res = ROOT / "results/RESULTS.md"
    if res.exists():
        card = card.replace("<!-- RESULTS -->", res.read_text(encoding="utf-8"))
    (out / "README.md").write_text(card, encoding="utf-8")
    extras = ["results/chart.png", "results/RESULTS.md", "eval/gold_eval.jsonl", "eval/evaluate.py",
              "eval/report.py", "scamshield_common.py"]
    extras += [str(p.relative_to(ROOT)) for p in sorted((ROOT / "docs/screenshots").glob("*.png"))]  # linked from the card
    for extra in extras:
        src = ROOT / extra
        if src.exists():
            dst = out / extra
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(src, dst)
    if "<!-- RESULTS -->" in card:
        print("WARNING: results/RESULTS.md not found - run the evaluation + report first!")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-dir", required=True)
    ap.add_argument("--hf-user", required=True)
    ap.add_argument("--kaggle-user", required=True)
    ap.add_argument("--name", default=MODEL_NAME)
    ap.add_argument("--dataset", help="optional: training data jsonl to publish as a dataset")
    ap.add_argument("--skip-hf", action="store_true"); ap.add_argument("--skip-kaggle", action="store_true")
    a = ap.parse_args()

    bundle = stage(pathlib.Path(a.model_dir))
    print(f"staged -> {bundle}")

    if not a.skip_hf:
        from huggingface_hub import HfApi
        api = HfApi()
        repo = f"{a.hf_user}/{a.name}"
        api.create_repo(repo, exist_ok=True, repo_type="model", private=False)
        api.upload_folder(folder_path=str(bundle), repo_id=repo, commit_message="Release ScamShield open weights")
        api.update_repo_settings(repo, private=False, repo_type="model")
        print(f"Hugging Face model: https://huggingface.co/{repo}")
        if a.dataset:
            drepo = f"{a.hf_user}/{a.name}-dataset"
            api.create_repo(drepo, exist_ok=True, repo_type="dataset", private=False)
            api.upload_file(path_or_fileobj=a.dataset, path_in_repo="train.jsonl", repo_id=drepo, repo_type="dataset")
            api.upload_file(path_or_fileobj=str(ROOT / "release/DATASET_CARD.md"), path_in_repo="README.md",
                            repo_id=drepo, repo_type="dataset")
            api.update_repo_settings(drepo, private=False, repo_type="dataset")
            print(f"Hugging Face dataset: https://huggingface.co/datasets/{drepo}")

    if not a.skip_kaggle:
        import kagglehub
        slug = model_slug(a.name)
        handle = f"{a.kaggle_user}/{slug}/transformers/default"
        kagglehub.model_upload(handle, str(bundle), license_name="Apache 2.0",
                               version_notes="ScamShield open weights - Adaptive Intelligence Challenge")
        print(f"Kaggle model: https://www.kaggle.com/models/{a.kaggle_user}/{slug}")
        print("On Kaggle, open the model page and fill in the description (paste the model card summary).")
        if a.dataset:
            ddir = ROOT / "outputs/kaggle_dataset"; ddir.mkdir(parents=True, exist_ok=True)
            shutil.copy(a.dataset, ddir / "train.jsonl")
            shutil.copy(ROOT / "release/DATASET_CARD.md", ddir / "README.md")
            kagglehub.dataset_upload(f"{a.kaggle_user}/{slug}-dataset", str(ddir),
                                     version_notes="ScamShield training data (built with Adaption)")
            print(f"Kaggle dataset: https://www.kaggle.com/datasets/{a.kaggle_user}/{slug}-dataset")


if __name__ == "__main__":
    main()
