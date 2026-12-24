"""Fill the "Medical Imaging & Deep Learning Projects" section of docs/index.html with the 10 project cards.

    python tools/build_portfolio.py [--repos-dir ..]

Project info comes from projects/*/config.yaml; metrics + figures from  <repos-dir>/<repo>/results/<name>/metrics.json
(sibling project repos), falling back to ./results/<name>/. A project with no results shows "results to be published":
nothing is ever invented. Re-run after each project finishes training, then commit and push.
"""
import argparse
import html
import json
import shutil
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
DOCS = REPO / "docs"
START, END = "<!-- MI-PROJECTS:START -->", "<!-- MI-PROJECTS:END -->"
LABEL = {"auc": "AUC", "accuracy": "Accuracy", "macro_f1": "Macro-F1", "qwk": "QWK", "dice": "Dice", "iou": "IoU"}
FIGS = ["gradcam.png", "predictions.png", "confusion.png", "roc.png", "curves.png"]  # first one is the card image
CAVEAT = {
    "02_pneumonia_xray": "Equal accuracy to the baseline; differences are within noise.",
    "03_brain_tumor_mri": "Equivalent to the baseline (about 2 images apart).",
    "04_covid_radiography": "Single run; modest gain on imbalanced classes.",
    "06_breast_ultrasound": "117 test images; baseline used 10 epochs and 1 fold, ours 5 folds, so not like-for-like.",
    "07_lung_colon_histopathology": "Saturated benchmark (both 99.94%); LC25000 is augmented, so near-duplicates may leak.",
    "08_alzheimer_mri": "No baseline run; split by image (no patient IDs), so scores are likely optimistic.",
    "09_lgg_mri_segmentation": "Not like-for-like: different encoder and 10 vs up to 40 epochs.",
}
ICONS = {"Dermoscopy": "dermatology", "Chest X-ray": "pulmonology", "MRI": "neurology", "Microscopy": "microbiology",
         "Ultrasound": "monitor_heart", "Histopathology": "biotech", "Retinal fundus": "visibility"}
CHIP = "px-sm py-xs rounded-sm bg-surface-subtle text-on-surface border border-outline-variant font-mono text-mono-sm"
e = html.escape


def headline(m):
    if not m:
        return None
    for k in LABEL:
        if m["test"].get(k) is not None:
            return k, m["test"][k]


def card(p):
    ours, base = p["ours"], p["baseline"]
    h = headline(ours)
    if h:
        b = base["test"].get(h[0]) if base else None
        delta = f' <span class="text-success">({h[1] - b:+.4f} vs ResNet50 baseline)</span>' if b is not None else ""
        metric = (f'<div class="font-mono text-mono-md tabular-nums text-on-surface">{LABEL[h[0]]} <b>{h[1]:.4f}</b>{delta}'
                  f'<div class="text-on-surface-variant text-mono-sm">{e(str(ours.get("model")))} · {ours.get("img_size")}px · held-out test split</div></div>')
    else:
        metric = '<p class="font-mono text-mono-sm text-on-surface-variant">Code published on GitHub · results to be published after GPU training</p>'
    cav = f'<p class="font-mono text-mono-sm text-on-surface-variant">Note: {e(CAVEAT[p["name"]])}</p>' if p["name"] in CAVEAT and ours else ""
    fig = f'<img src="{e(p["figures"][0])}" alt="Results figure for {e(p["title"])}" loading="lazy" class="w-full rounded-md border border-outline-variant">' if p["figures"] else ""
    return f'''          <article class="h-full bg-surface-card border border-outline-variant rounded-md p-lg flex flex-col justify-between gap-md hover:border-primary transition-colors duration-state-change ease-state-change">
            <div class="flex flex-col gap-sm">
              <header class="flex items-start justify-between gap-md">
                <h3 class="font-headline text-title-md text-on-surface inline-flex items-start gap-sm"><span class="material-symbols-outlined text-primary" aria-hidden="true">{ICONS.get(p["modality"].split(" (")[0], "biotech")}</span><span>{e(p["title"])}</span></h3>
                <span class="inline-flex items-center px-sm py-xs rounded-sm bg-primary-container text-on-primary-container font-mono text-mono-sm shrink-0">{e(p["modality"])}</span>
              </header>
              <p class="font-body text-body-sm text-on-surface-variant text-pretty">{e(p["summary"])}</p>
              {metric}
              {cav}
              {fig}
            </div>
            <footer class="pt-sm border-t border-outline-variant flex flex-wrap items-center gap-lg">
              <a href="{e(p["repo_url"])}" target="_blank" rel="noopener noreferrer" class="inline-flex items-center gap-xs font-label text-label-md text-primary hover:underline">
                <span class="material-symbols-outlined text-title-md" aria-hidden="true">code</span>Source code</a>
              <a href="{e(p["kaggle"]["url"])}" target="_blank" rel="noopener noreferrer" class="inline-flex items-center gap-xs font-label text-label-md text-on-surface hover:text-primary">
                <span class="material-symbols-outlined text-title-md" aria-hidden="true">database</span>Dataset</a>
            </footer>
          </article>'''


def slim(m):
    if not m:
        return None
    t = {k: v for k, v in m["test"].items() if k not in ("report", "confusion_matrix", "thresholds")}
    return {"model": m.get("model"), "img_size": m.get("img_size"), "folds": m.get("folds", 1), "test": t}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repos-dir", default=str(REPO.parent))
    a = ap.parse_args()
    rd = Path(a.repos_dir)
    meta = yaml.safe_load(open(REPO / "repos.yaml")) if (REPO / "repos.yaml").exists() else {"user": "send-to-irfan", "repos": {}}
    (DOCS / "img").mkdir(parents=True, exist_ok=True)
    projects = []
    for cfgp in sorted((REPO / "projects").glob("*/config.yaml")):
        c = yaml.safe_load(open(cfgp)); n = c["name"]
        repo = meta["repos"].get(n, "")
        dirs = ([rd / repo / "results"] if repo else []) + [REPO / "results"]
        find = lambda name: next((d / name for d in dirs if (d / name / "metrics.json").exists()), None)
        od, bd = find(n), find(n + "_baseline")
        load = lambda d: json.load(open(d / "metrics.json")) if d else None
        figs = []
        for f in FIGS:
            if od and (od / f).exists():
                shutil.copy(od / f, DOCS / "img" / f"{n}_{f}"); figs.append(f"img/{n}_{f}")
        projects.append({"name": n, "title": c["title"], "modality": c["modality"], "summary": c["summary"], "kaggle": c["kaggle"],
                         "repo_url": f"https://github.com/{meta['user']}/{repo}", "ours": slim(load(od)), "baseline": slim(load(bd)),
                         "figures": figs})
    page = DOCS / "index.html"
    t = page.read_text(encoding="utf-8")
    assert START in t and END in t, "markers missing in docs/index.html (run tools/patch_portfolio_page.py first)"
    cards = '        <div class="grid grid-cols-1 md:grid-cols-2 gap-lg items-stretch">\n' + "\n".join(card(p) for p in projects) + "\n        </div>"
    i, j = t.index(START) + len(START), t.index(END)
    page.write_text(t[:i] + "\n" + cards + "\n        " + t[j:], encoding="utf-8")
    json.dump(projects, open(DOCS / "projects.json", "w"), indent=2)
    print(f"portfolio: {len(projects)} project cards, {sum(1 for p in projects if p['ours'])} with results")


if __name__ == "__main__":
    main()
