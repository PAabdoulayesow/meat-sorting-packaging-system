"""Builds the production / traceability dashboard (static HTML, EN and FR) from the MES database.

    python -m plant_sim.plant --db plant.db
    python -m dashboard.build --db plant.db      -> dashboard/out/dashboard_en.html, dashboard_fr.html
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import sqlite3
from pathlib import Path

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from plant_sim.trace import backward, forward  # noqa: E402
from vision import grading, label_check  # noqa: E402
from vision.synth import box_top_image, ribeye_image  # noqa: E402

OUT = Path(__file__).resolve().parent / "out"
T = {
    "en": dict(title="Meat sorting & packaging system — production day", kpi="Key figures", carc="Carcasses",
               pieces="Pieces graded by camera", boxes="Boxes packed", pallets="Pallets shipped", kg="Net kg shipped",
               relabel="Boxes re-labelled (vision)", md="Metal rejects (held)", grade="Grade distribution (FAB-VIS-01)",
               lanes="Boxes per sortation lane", cl="Trim combos: chemical lean (TRM-XR-01)", flow="Station messages to MES",
               vision="Vision systems", trace="Traceability example (recall drill)", back="Backward: box →",
               fwd="Forward: carcass →", blend="81CL blend plan", note="Simulation of the 2015–2016 project, republished 2026."),
    "fr": dict(title="Système de tri et d'emballage de viande — journée de production", kpi="Chiffres clés",
               carc="Carcasses", pieces="Pièces classées par caméra", boxes="Boîtes emballées", pallets="Palettes expédiées",
               kg="kg nets expédiés", relabel="Boîtes ré-étiquetées (vision)", md="Rejets métal (retenus)",
               grade="Répartition des qualités (FAB-VIS-01)", lanes="Boîtes par voie de tri",
               cl="Bacs de parures : maigre chimique (TRM-XR-01)", flow="Messages des postes vers le MES",
               vision="Systèmes de vision", trace="Exemple de traçabilité (exercice de rappel)", back="Amont : boîte →",
               fwd="Aval : carcasse →", blend="Plan de mélange 81CL",
               note="Simulation du projet 2015–2016, publié en 2026."),
}


def fig_b64(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=110, bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode()


def img_b64(img) -> str:
    return base64.b64encode(cv2.imencode(".png", img)[1].tobytes()).decode()


def barh(labels, values, title):
    fig, ax = plt.subplots(figsize=(4.6, 2.8))
    ax.barh([str(x) for x in labels][::-1], values[::-1], color="#4a6072")
    ax.set_title(title, fontsize=10)
    ax.tick_params(labelsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    return fig_b64(fig)


def bar(labels, values, title):
    fig, ax = plt.subplots(figsize=(4.6, 2.8))
    ax.bar([str(x) for x in labels], values, color="#4a6072")
    ax.set_title(title, fontsize=10)
    for i, v in enumerate(values):
        ax.text(i, v, str(round(v, 1)), ha="center", va="bottom", fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    return fig_b64(fig)


def build(db_path: Path, media: Path | None = None) -> list[Path]:
    db = sqlite3.connect(db_path)
    q = lambda s: db.execute(s).fetchall()  # noqa: E731
    grades = q("SELECT grade, COUNT(*) FROM cut_grading GROUP BY grade ORDER BY CASE grade "
               "WHEN 'A' THEN 1 WHEN 'AA' THEN 2 WHEN 'AAA' THEN 3 WHEN 'Prime' THEN 4 ELSE 5 END")
    lanes = q("SELECT lane, COUNT(*) FROM box WHERE lane IS NOT NULL GROUP BY lane")
    combos = q("SELECT combo_id, cl FROM combo ORDER BY combo_id")
    flow = q("SELECT equipment, COUNT(*) FROM event GROUP BY equipment ORDER BY 2 DESC LIMIT 10")
    k = dict(
        carc=q("SELECT COUNT(*) FROM carcass_in")[0][0], pieces=q("SELECT COUNT(*) FROM cut_grading")[0][0],
        boxes=q("SELECT COUNT(*) FROM box")[0][0], pallets=q("SELECT COUNT(*) FROM pallet")[0][0],
        kg=round(q("SELECT SUM(net_g) FROM pallet")[0][0] / 1000), relabel=q("SELECT COUNT(*) FROM box WHERE label_vis='RELABEL'")[0][0],
        md=q("SELECT COUNT(*) FROM box WHERE md_result='REJECT'")[0][0])
    serial = q("SELECT serial FROM box WHERE md_result='PASS' ORDER BY serial LIMIT 1 OFFSET 30")[0][0]
    cid = q("SELECT carcass_id FROM carcass_in ORDER BY carcass_id LIMIT 1 OFFSET 6")[0][0]
    bk, fw = backward(db, serial), forward(db, cid)
    blend = json.loads(q("SELECT payload FROM event WHERE type='BlendPlan'")[0][0])

    # vision samples
    samples = []
    for marb, seed in ((0.03, 3), (0.12, 4)):
        img = ribeye_image(marb, 85, seed)
        samples.append(grading.annotate(img, grading.measure(img)))
    for kw in ({}, {"angle_deg": 11}):
        img = box_top_image(**kw)
        samples.append(label_check.annotate(img, label_check.inspect(img)))
    if media:
        for i, s in enumerate(samples):
            cv2.imwrite(str(media / f"vision_{['grading_AA', 'grading_Prime', 'label_pass', 'label_fail'][i]}.png"), s)

    charts = {}
    files = []
    OUT.mkdir(exist_ok=True)
    for lang, t in T.items():
        charts["g"] = bar([g for g, _ in grades], [n for _, n in grades], t["grade"])
        charts["l"] = bar([f"{l}" for l, _ in lanes], [n for _, n in lanes], t["lanes"])
        charts["c"] = bar([c[-3:] for c, _ in combos], [cl for _, cl in combos], t["cl"])
        charts["f"] = barh([e for e, _ in flow], [n for _, n in flow], t["flow"])
        kpis = "".join(f"<div class='k'><b>{k[x]}</b><span>{t[x]}</span></div>" for x in
                       ("carc", "pieces", "boxes", "pallets", "kg", "relabel", "md"))
        imgs = "".join(f"<img src='data:image/png;base64,{img_b64(s)}'>" for s in samples)
        carc_list = ", ".join(c for c, _ in bk["carcasses"][:6]) + (" …" if len(bk["carcasses"]) > 6 else "")
        html = f"""<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><title>{t['title']}</title>
<style>body{{font-family:Arial;background:#e4e4e4;margin:0;padding:16px;color:#222}}h1{{font-size:20px;margin:0 0 4px}}
.small{{color:#555;font-size:12px}}.row{{display:flex;flex-wrap:wrap;gap:10px;margin-top:10px}}
.k{{background:#fff;border:1px solid #bbb;padding:10px 14px;min-width:120px}}.k b{{display:block;font-size:24px}}
.k span{{font-size:12px;color:#555}}.card{{background:#fff;border:1px solid #bbb;padding:10px}}
h2{{font-size:13px;text-transform:uppercase;color:#555;margin:0 0 6px}}img{{max-width:100%}}
.v img{{width:300px;margin:3px}}td{{padding:3px 8px;border-bottom:1px solid #ddd;font-size:13px}}</style></head><body>
<h1>{t['title']}</h1><div class="small">{t['note']}</div>
<h2 style="margin-top:12px">{t['kpi']}</h2><div class="row">{kpis}</div>
<div class="row"><div class="card"><img src="data:image/png;base64,{charts['g']}"></div>
<div class="card"><img src="data:image/png;base64,{charts['l']}"></div>
<div class="card"><img src="data:image/png;base64,{charts['c']}"></div>
<div class="card"><img src="data:image/png;base64,{charts['f']}"></div></div>
<div class="row"><div class="card v"><h2>{t['vision']}</h2>{imgs}</div></div>
<div class="row"><div class="card"><h2>{t['trace']}</h2><table>
<tr><td>{t['back']}</td><td>{bk['box']} · {bk['product']} · {bk['net_kg']} kg → lot {bk['lot']} → {len(bk['carcasses'])} carcasses ({carc_list}) · pallet {bk['pallet']} · {bk['customer']}</td></tr>
<tr><td>{t['fwd']}</td><td>{fw['carcass']} → lots {', '.join(fw['lots'])} → {fw['boxes']} boxes → {len(fw['pallets'])} pallets → {', '.join(fw['customers'])}</td></tr>
<tr><td>{t['blend']}</td><td>fat trim {blend['fat_kg']} kg + lean trim {blend['lean_kg']} kg → {blend['check_CL']} CL</td></tr>
</table></div></div></body></html>"""
        f = OUT / f"dashboard_{lang}.html"
        f.write_text(html, encoding="utf-8")
        files.append(f)
    return files


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--db", default="plant.db")
    p.add_argument("--media", default=None)
    a = p.parse_args()
    print(build(Path(a.db), Path(a.media) if a.media else None))
