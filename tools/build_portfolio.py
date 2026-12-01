"""Aggregate real results into docs/projects.json and copy figures to docs/img/.

    python tools/build_portfolio.py [--repos-dir ..]

Looks for each project's results in  <repos-dir>/<repo>/results/<name>/metrics.json  (sibling project repos),
falling back to ./results/<name>/. Projects without results show as "pending" on the site.
"""
import argparse
import json
import shutil
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "docs"
FIGS = ["confusion.png", "roc.png", "curves.png", "gradcam.png", "predictions.png"]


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
    meta = yaml.safe_load(open(REPO / "repos.yaml")) if (REPO / "repos.yaml").exists() else {"user": "", "repos": {}}
    (OUT / "img").mkdir(parents=True, exist_ok=True)
    projects = []
    for cfgp in sorted((REPO / "projects").glob("*/config.yaml")):
        c = yaml.safe_load(open(cfgp)); n = c["name"]
        repo = meta["repos"].get(n)
        dirs = ([rd / repo / "results"] if repo else []) + [REPO / "results"]

        def find(name):
            for d in dirs:
                if (d / name / "metrics.json").exists():
                    return d / name
            return None
        ours_d, base_d = find(n), find(n + "_baseline")
        load = lambda d: json.load(open(d / "metrics.json")) if d else None
        figs = []
        for f in FIGS:
            if ours_d and (ours_d / f).exists():
                shutil.copy(ours_d / f, OUT / "img" / f"{n}_{f}"); figs.append(f"img/{n}_{f}")
        projects.append({"name": n, "title": c["title"], "modality": c["modality"], "task": c.get("task", "classification"),
                         "summary": c["summary"], "kaggle": c["kaggle"], "ideas": c["ideas"],
                         "repo_url": f"https://github.com/{meta['user']}/{repo}" if repo else "",
                         "ours": slim(load(ours_d)), "baseline": slim(load(base_d)), "figures": figs})
    profile = yaml.safe_load(open(REPO / "portfolio.yaml"))
    json.dump({"profile": profile, "projects": projects}, open(OUT / "projects.json", "w"), indent=2)
    done = sum(1 for p in projects if p["ours"])
    print(f"portfolio data: {len(projects)} projects, {done} with results")


if __name__ == "__main__":
    main()
