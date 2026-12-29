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
    "10_aptos_diabetic_retinopathy": "QWK 0.911 is on a 550-image hold-out of the public training labels. A late submission to the closed competition scored 0.914 private and 0.762 public QWK on the hidden test set (unranked, no medal; the gap between the two was not investigated). The baseline used 10 epochs and 1 fold; ours used 20 epochs and 5 folds.",
    "01_skin_cancer": "The ResNet50 baseline scored higher (93.1% vs 89.7%), so ConvNeXt did not win here. An earlier run with duplicated test images was discarded.",
    "02_pneumonia_xray": "Same accuracy as the baseline; the small differences are within noise.",
    "03_brain_tumor_mri": "Equivalent to the baseline, about two images apart.",
    "04_covid_radiography": "Single run with a modest gain on the imbalanced classes.",
    "06_breast_ultrasound": "Only 117 test images. The baseline ran 10 epochs on one fold and ours used 5 folds, so it is not a fair like-for-like comparison.",
    "07_lung_colon_histopathology": "Both models score 99.94%, so the benchmark is saturated. LC25000 is augmented, so near-duplicates may leak across the split.",
    "08_alzheimer_mri": "No baseline was run. The split is by image because there are no patient IDs, so the scores are probably optimistic.",
    "09_lgg_mri_segmentation": "Not like-for-like: different encoder, and 10 versus up to 40 epochs.",
}
ICONS = {"Dermoscopy": "dermatology", "Chest X-ray": "pulmonology", "MRI": "neurology", "Microscopy": "microbiology",
         "Ultrasound": "monitor_heart", "Histopathology": "biotech", "Retinal fundus": "visibility"}
ILLUS = {"01_skin_cancer": "img/projects/skin_cancer.svg", "10_aptos_diabetic_retinopathy": "img/projects/aptos_dr.svg"}
PENDING = {}
SHORT = {"02_pneumonia_xray": "Pneumonia X-ray", "03_brain_tumor_mri": "Brain tumour MRI", "04_covid_radiography": "COVID radiography",
         "05_malaria_cells": "Malaria cells", "06_breast_ultrasound": "Breast ultrasound", "07_lung_colon_histopathology": "Lung and colon histology",
         "08_alzheimer_mri": "Alzheimer MRI", "09_lgg_mri_segmentation": "LGG segmentation (Dice)",
         "01_skin_cancer": "Skin cancer", "10_aptos_diabetic_retinopathy": "APTOS retinopathy"}
NOT_LIKE = {"06_breast_ultrasound", "09_lgg_mri_segmentation", "10_aptos_diabetic_retinopathy"}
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
        metric = f'<p class="font-mono text-mono-sm text-on-surface-variant">{e(PENDING.get(p["name"], "The code is on GitHub. Results will be added after GPU training"))}</p>'
    if not p["figures"] and p["name"] in ILLUS:
        p = dict(p, figures=[ILLUS[p["name"]]])
    cav = f'<p class="font-mono text-mono-sm text-on-surface-variant">Note: {e(CAVEAT[p["name"]])}</p>' if p["name"] in CAVEAT and ours else ""
    fig = f'<img src="{e(p["figures"][0])}" alt="{"Illustration" if p["figures"][0].endswith(".svg") else "Results figure"} for {e(p["title"])}" loading="lazy" class="w-full rounded-md border border-outline-variant">' if p["figures"] else ""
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
              <a href="{e(p["repo_url"])}#methodology-and-experimental-setup" target="_blank" rel="noopener noreferrer" class="inline-flex items-center gap-xs font-label text-label-md text-on-surface hover:text-primary">
                <span class="material-symbols-outlined text-title-md" aria-hidden="true">science</span>Method</a>
              <a href="{e(p["kaggle"]["url"])}" target="_blank" rel="noopener noreferrer" class="inline-flex items-center gap-xs font-label text-label-md text-on-surface hover:text-primary">
                <span class="material-symbols-outlined text-title-md" aria-hidden="true">database</span>Dataset</a>
            </footer>
          </article>'''


def method_html():
    items = [
        ("Data split", "A fixed 15% test set is held out once (seed 42) and never used to choose a model. Splits are stratified by label, and by patient for the LGG segmentation. Another 15% is used for validation and early stopping."),
        ("Models and training", "Pretrained ConvNeXt, EfficientNet or a U-Net, fine-tuned with AdamW, a cosine schedule, mixed precision, EMA weights and flip test-time augmentation. Epochs range from 8 to 40 and batch sizes from 16 to 64, depending on the project."),
        ("Baseline", "A plain ResNet50 (U-Net with ResNet34 for segmentation), 10 epochs, no extras, trained on the identical split."),
        ("Metrics", "Accuracy, balanced accuracy, macro-F1, AUC, sensitivity and specificity. Quadratic weighted kappa for APTOS, Dice and IoU for segmentation."),
        ("Explainability", "Grad-CAM heat maps for the classifiers and prediction overlays for segmentation. They are a sanity check, not proof."),
        ("Limits", "One seed per run, image-level splits where the datasets have no patient IDs, no external test sets. Differences of a point or two are within noise."),
        ("Next", "Several seeds, external validation sets, and patient-level splits wherever IDs exist."),
    ]
    rows = "".join(f'<div style="display:grid;grid-template-columns:minmax(110px,150px) 1fr;gap:12px;padding:8px 0;border-top:1px solid #e7e2d9"><dt class="font-label text-label-md text-on-surface">{e(k)}</dt><dd class="font-body text-body-sm text-on-surface-variant text-pretty" style="margin:0">{e(v)}</dd></div>' for k, v in items)
    return f'''<div class="bg-surface-card border border-outline-variant rounded-md p-lg flex flex-col gap-sm mb-lg">
          <h3 class="font-headline text-title-md text-on-surface">How every project is run</h3>
          <dl style="margin:0">{rows}</dl>
          <p class="font-body text-body-sm text-on-surface-variant">Each repository README has the full setup table and its own notes on what went wrong.</p></div>'''


def pct(v):
    return f"{v * 100:.2f}%"


def compare_html(projects):
    lo, hi, ticks = 0.75, 1.0, [0.75, 0.80, 0.85, 0.90, 0.95, 1.00]
    x = lambda v: max(0, min(100, (v - lo) / (hi - lo) * 100))
    rows = []
    for p in projects:
        o, b = p["ours"], p["baseline"]
        key = "dice" if p["name"] == "09_lgg_mri_segmentation" else "accuracy"
        if not o or o["test"].get(key) is None:
            continue
        ov = o["test"][key]; bv = b["test"].get(key) if b else None
        grid = "".join(f'<span style="position:absolute;left:{x(t):.2f}%;top:0;bottom:0;width:1px;background:#e2e8f0"></span>' for t in ticks)
        line = dot_b = ""
        if bv is not None:
            line = f'<span style="position:absolute;left:{x(min(ov, bv)):.2f}%;width:{abs(x(ov) - x(bv)):.2f}%;top:50%;height:4px;margin-top:-2px;border-radius:2px;background:{"#16a34a" if ov >= bv else "#dc2626"};opacity:.55"></span>'
            dot_b = f'<span title="ResNet50 baseline {pct(bv)}" style="position:absolute;left:{x(bv):.2f}%;top:50%;width:12px;height:12px;margin:-6px 0 0 -6px;border-radius:50%;background:#fff;border:2px solid #94a3b8;box-sizing:border-box"></span>'
        dot_o = f'<span title="Ours {pct(ov)}" style="position:absolute;left:{x(ov):.2f}%;top:50%;width:14px;height:14px;margin:-7px 0 0 -7px;border-radius:50%;background:#1d4ed8;box-shadow:0 0 0 2px #fff"></span>'
        if bv is None:
            right = f'<b style="color:#1d4ed8">{pct(ov)}</b> <span style="color:#64748b">no baseline run</span>'
        else:
            d = (ov - bv) * 100
            col = "#16a34a" if d >= 0.5 else "#dc2626" if d <= -0.5 else "#64748b"
            right = f'<span style="color:#64748b">{pct(bv)} \u2192</span> <b style="color:#1d4ed8">{pct(ov)}</b> <b style="color:{col}">{d:+.2f}</b>'
        mark = "\u2020" if p["name"] in NOT_LIKE else ""
        rows.append(f'''<div style="display:flex;flex-direction:column;gap:4px">
            <div class="font-mono text-mono-sm" style="display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap"><span class="text-on-surface">{e(SHORT[p["name"]])}{mark}</span><span>{right}</span></div>
            <div style="position:relative;height:22px;border-radius:4px;background:#f8fafc">{grid}{line}{dot_b}{dot_o}</div></div>''')
    axis = "".join(f'<span style="position:absolute;left:{x(t):.2f}%;transform:translateX(-50%)">{int(t * 100)}%</span>' for t in ticks)
    return f'''<div class="bg-surface-card border border-outline-variant rounded-md p-lg flex flex-col gap-md mb-lg">
          <div class="flex flex-wrap items-baseline justify-between gap-sm"><h3 class="font-headline text-title-md text-on-surface">Baseline vs. our model</h3>
            <div class="font-mono text-mono-sm text-on-surface-variant" style="display:flex;gap:14px;align-items:center"><span><span style="display:inline-block;width:11px;height:11px;border-radius:50%;border:2px solid #94a3b8;background:#fff;vertical-align:-1px"></span> ResNet50 baseline</span><span><span style="display:inline-block;width:12px;height:12px;border-radius:50%;background:#1d4ed8;vertical-align:-2px"></span> Ours</span></div></div>
          <p class="font-body text-body-sm text-on-surface-variant">Accuracy on the held-out test split (Dice for segmentation). Both models use the identical split. The axis starts at 75%, not zero, so small differences look bigger than they are.</p>
          <div style="display:flex;flex-direction:column;gap:14px">{"".join(rows)}
            <div class="font-mono text-mono-sm text-on-surface-variant" style="position:relative;height:16px">{axis}</div></div>
          <p class="font-mono text-mono-sm text-on-surface-variant">\u2020 Not like-for-like: the baseline was trained for fewer epochs (and on one fold for breast ultrasound and APTOS, with a different encoder for LGG).</p>
        </div>'''


def metrics_html(projects):
    cols = [("auc", "AUC"), ("accuracy", "Accuracy"), ("macro_f1", "Macro-F1"), ("balanced_accuracy", "Bal. acc."), ("sensitivity", "Sensitivity"), ("specificity", "Specificity")]
    th = 'class="font-mono text-mono-sm text-on-surface-variant" style="text-align:right;padding:8px 10px;white-space:nowrap"'
    out = [f'<tr style="border-bottom:1px solid #cbd5e1"><th class="font-mono text-mono-sm text-on-surface-variant" style="text-align:left;padding:8px 10px">Project</th><th {th}>Test n</th>' + "".join(f"<th {th}>{n}</th>" for _, n in cols) + "</tr>"]
    for p in projects:
        o, b = p["ours"], p["baseline"]
        if not o:
            continue
        td = 'style="text-align:right;padding:6px 10px;white-space:nowrap" class="font-mono text-mono-sm tabular-nums"'
        name = f'<td style="padding:6px 10px;white-space:nowrap" class="font-body text-body-sm text-on-surface">{e(SHORT[p["name"]].replace(" (Dice)", ""))}<div class="font-mono text-mono-sm text-on-surface-variant">{e(str(o.get("model")))}</div></td>'
        if p["name"] == "09_lgg_mri_segmentation":
            def seg(m):
                return f'Dice {m["test"]["dice"]:.4f} \u00b7 IoU {m["test"]["iou"]:.4f}'
            cell = f'<td colspan="6" {td}><b style="color:#1d4ed8">{seg(o)}</b>' + (f'<div style="color:#64748b">baseline {seg(b)}</div>' if b else "") + "</td>"
            out.append(f'<tr style="border-bottom:1px solid #e2e8f0">{name}<td {td}>{o["test"].get("n", "")}</td>{cell}</tr>')
            continue
        cells = ""
        for k, _ in cols:
            v = o["test"].get(k); bv = b["test"].get(k) if b else None
            cells += f'<td {td}>' + (f'<b style="color:#1d4ed8">{v:.4f}</b>' if v is not None else "none") + (f'<div style="color:#64748b">{bv:.4f}</div>' if bv is not None else "") + "</td>"
        out.append(f'<tr style="border-bottom:1px solid #e2e8f0">{name}<td {td}>{o["test"].get("n", "")}</td>{cells}</tr>')
    return f'''<div class="bg-surface-card border border-outline-variant rounded-md p-lg flex flex-col gap-sm mb-lg">
          <h3 class="font-headline text-title-md text-on-surface">Performance metrics (held-out test split)</h3>
          <p class="font-body text-body-sm text-on-surface-variant">Blue: our model. Grey underneath: the ResNet50 baseline on the same split. Single runs, no confidence intervals.</p>
          <div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse">{"".join(out)}</table></div></div>'''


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
    cards = '        ' + method_html() + '\n        ' + compare_html(projects) + '\n        ' + metrics_html(projects) + '\n        <div class="grid grid-cols-1 md:grid-cols-2 gap-lg items-stretch">\n' + "\n".join(card(p) for p in projects) + "\n        </div>"
    i, j = t.index(START) + len(START), t.index(END)
    page.write_text(t[:i] + "\n" + cards + "\n        " + t[j:], encoding="utf-8")
    json.dump(projects, open(DOCS / "projects.json", "w"), indent=2)
    print(f"portfolio: {len(projects)} project cards, {sum(1 for p in projects if p['ours'])} with results")


if __name__ == "__main__":
    main()
