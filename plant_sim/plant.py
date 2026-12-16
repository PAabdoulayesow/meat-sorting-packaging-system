"""One production day of the sorting & packaging system, end to end.

Every station publishes its result to the MES (event table, JSON payload) and the
MES builds the traceability chain carcass -> graded piece -> lot -> box -> pallet.

    python -m plant_sim.plant --carcasses 40 --db plant.db
"""
from __future__ import annotations

import argparse
import json
import random
import sqlite3
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

from vision import grading
from vision.synth import box_top_image, ribeye_image
from vision import label_check

from . import gs1
from .blend import blended_cl, pearson_square
from .sortation import END_LANE, Sorter

HERE = Path(__file__).resolve().parent
PRODUCTS = {   # product: (GTIN item ref, pieces per box, kg per piece mean)
    "RIBEYE": ("10001", 3, 6.5), "STRIPLOIN": ("10002", 3, 7.2),
    "CHUCK": ("20001", 1, 24.0), "ROUND": ("20002", 1, 25.0), "BRISKET": ("20003", 2, 9.5),
}
ROUTING = {"RIBEYE": 1, "STRIPLOIN": 2, "CHUCK": 3, "ROUND": 3, "BRISKET": 4}
GRADE_MIX = [("A", 0.05, 0.010), ("AA", 0.25, 0.030), ("AAA", 0.55, 0.060), ("Prime", 0.15, 0.115)]
CUSTOMERS = ["Retail DC Calgary", "Foodservice Edmonton", "Export Vancouver"]
BOXES_PER_PALLET = 40


class MES:
    def __init__(self, path: Path):
        path.unlink(missing_ok=True)
        self.db = sqlite3.connect(path)
        self.db.executescript((HERE / "schema.sql").read_text())

    def publish(self, ts: datetime, area: str, equipment: str, type_: str, ref: str, payload: dict) -> None:
        self.db.execute("INSERT INTO event(ts, area, equipment, type, ref, payload) VALUES (?,?,?,?,?,?)",
                        (ts.isoformat(timespec="seconds"), area, equipment, type_, ref, json.dumps(payload)))


def run(n_carcasses: int, db_path: Path, day: date = date(2026, 12, 16), seed: int = 7) -> MES:
    rng = random.Random(seed)
    mes = MES(db_path)
    t = datetime.combine(day, datetime.min.time()) + timedelta(hours=6)
    lots: dict[str, set] = defaultdict(set)
    pieces_by_lot_product: dict[tuple, list] = defaultdict(list)
    trim = {"LEAN": [], "FAT": []}

    # ---- 1. carcasses arrive from the slaughter system (interface) ----------------------
    for n in range(1, n_carcasses + 1):
        cid = f"C{day:%y%m%d}{n:04d}"
        tag = "124" + "".join(str(rng.randint(0, 9)) for _ in range(12))
        hot = round(rng.gauss(365, 35), 1)
        mes.db.execute("INSERT INTO carcass_in VALUES (?,?,?,?)", (cid, tag, hot, (t - timedelta(days=2)).isoformat()))
        grade_name, marb = rng.choices([(g, m) for g, _, m in GRADE_MIX], [w for _, w, _ in GRADE_MIX])[0]

        # ---- 2. FAB-VIS-01 grades each rib / loin piece --------------------------------
        for k, product in enumerate(["RIBEYE", "RIBEYE", "STRIPLOIN", "STRIPLOIN"]):
            t += timedelta(seconds=rng.randint(10, 20))
            pid = f"{cid}-{k + 1}"
            img = ribeye_image(max(0.004, rng.gauss(marb, 0.004)), rea_cm2=rng.uniform(70, 105),
                               seed=rng.randint(0, 10 ** 6))
            r = grading.measure(img)
            grade = r.grade if r.ok else "MANUAL"
            mes.db.execute("INSERT INTO cut_grading VALUES (?,?,?,?,?,?,?)",
                           (pid, cid, t.isoformat(), r.rea_cm2, r.marbling_pct, grade, int(r.ok)))
            mes.publish(t, "Fabrication", "FAB-VIS-01", "PieceGraded", pid,
                        {"grade": grade, "area_cm2": r.rea_cm2, "marbling_pct": r.marbling_pct})
            mes.publish(t, "Fabrication", "FAB-SRT-01", "GradeLane", pid, {"lane": grade})
            lot = f"L{day:%y%m%d}-{grade}"
            lots[lot].add(cid)
            pieces_by_lot_product[(lot, product)].append(rng.gauss(PRODUCTS[product][2], 0.6))

        # ---- 3. commodity primals follow the carcass majority grade lot ------------------
        lot = f"L{day:%y%m%d}-{grade_name}"
        lots[lot].add(cid)
        for product in ("CHUCK", "ROUND", "BRISKET", "BRISKET"):
            pieces_by_lot_product[(lot, product)].append(rng.gauss(PRODUCTS[product][2], 1.5))
        trim["LEAN"].append(hot * 0.07)
        trim["FAT"].append(hot * 0.05)

    for lot, cids in lots.items():
        mes.db.execute("INSERT INTO prod_lot VALUES (?,?,?)", (lot, day.isoformat(), lot.split("-", 1)[1]))
        mes.db.executemany("INSERT INTO lot_carcass VALUES (?,?)", [(lot, c) for c in sorted(cids)])

    # ---- 4. trim: combos weighed (TRM-SC-03) and analysed (TRM-XR-01) ---------------------
    n_combo = 0
    for kind, kgs in trim.items():
        total, mean_cl = sum(kgs), (88.0 if kind == "LEAN" else 52.0)
        while total > 0:
            n_combo += 1
            kg = min(900.0, total)
            total -= kg
            cl = round(rng.gauss(mean_cl, 1.5 if kind == "LEAN" else 3.0), 1)
            cid = f"CB{day:%y%m%d}{n_combo:03d}"
            mes.db.execute("INSERT INTO combo VALUES (?,?,?,?,?)", (cid, f"L{day:%y%m%d}-TRIM", kind, round(kg, 1), cl))
            mes.publish(t, "Trim", "TRM-XR-01", "ComboAnalysed", cid, {"kind": kind, "kg": round(kg, 1), "CL": cl})

    # ---- 5. packaging cell PK1 -> 6. sortation SRT -> 7. palletizing PAL ---------------
    sorter = Sorter(ROUTING)
    serial = 0
    lane_boxes: dict[int, list] = defaultdict(list)
    n_pallet = 0

    def build_pallet(lane: int, boxes: list, ts: datetime) -> None:
        nonlocal n_pallet
        n_pallet += 1
        sscc = gs1.sscc18(n_pallet)
        net = sum(b[1] for b in boxes)
        customer = CUSTOMERS[(n_pallet - 1) % len(CUSTOMERS)]
        mes.db.execute("INSERT INTO pallet VALUES (?,?,?,?,?,?)", (sscc, lane, len(boxes), net, ts.isoformat(), customer))
        mes.db.executemany("UPDATE box SET pallet=? WHERE serial=?", [(sscc, b[0]) for b in boxes])
        mes.publish(ts, "Palletizing", "PAL-LB-02", "PalletLabelled", sscc,
                    {"label": gs1.pallet_label(sscc, len(boxes), net), "customer": customer})

    for (lot, product), weights in sorted(pieces_by_lot_product.items()):
        per_box = PRODUCTS[product][1]
        for i in range(0, len(weights), per_box):
            t += timedelta(seconds=rng.randint(4, 8))
            serial += 1
            sn = f"{serial:06d}"
            net_g = int(sum(weights[i:i + per_box]) * 1000)
            gtin = gs1.gtin14(PRODUCTS[product][0], indicator="9")
            label = gs1.box_label(gtin, net_g, day, sn, lot)
            md = "REJECT" if rng.random() < 0.004 else "PASS"
            ok = label_check.inspect(box_top_image(angle_deg=rng.choice([0, 0, 0, 0, 0, 0, 0, 0, 0, 9]),
                                                   seed=serial)).passed
            vis = "PASS" if ok else "RELABEL"
            mes.publish(t, "Packaging", "PK1-CW-01", "BoxWeighed", sn, {"net_g": net_g, "lot": lot})
            mes.publish(t, "Packaging", "PK1-MD-01", "MetalCheck", sn, {"result": md})
            mes.publish(t, "Packaging", "PK1-VIS-01", "LabelCheck", sn, {"result": vis})
            mes.db.execute("INSERT INTO box(serial, lot, product, gtin, net_g, packed_ts, md_result, label_vis, label)"
                           " VALUES (?,?,?,?,?,?,?,?,?)", (sn, lot, product, gtin, net_g, t.isoformat(), md, vis, label))
            if md == "REJECT":
                continue                                    # held in locked bin, QA decision, never shipped
            noread = rng.random() < 0.005
            sorter.scan(None if noread else sn, product)
            lane = None
            for _ in range(400):                            # belt runs until the box is sorted
                fired = sorter.step(25.0)
                done = sorter.step(0.0, {ln: True for ln in fired}) if fired else []
                if sn in sorter.sorted or (noread and "NOREAD" in sorter.sorted):
                    lane = sorter.sorted.pop(sn if not noread else "NOREAD")
                    break
            if lane == END_LANE:                            # manual re-scan at end of sorter
                lane = ROUTING[product]
                mes.publish(t, "Sortation", "SRT-SCN-01", "NoRead", sn, {"action": "manual rescan"})
            mes.db.execute("UPDATE box SET lane=? WHERE serial=?", (lane, sn))
            mes.publish(t, "Sortation", f"SRT-DV-0{lane}", "BoxDiverted", sn, {"lane": lane})
            lane_boxes[lane].append((sn, net_g))
            if len(lane_boxes[lane]) == BOXES_PER_PALLET:
                build_pallet(lane, lane_boxes.pop(lane), t)

    for lane, boxes in sorted(lane_boxes.items()):        # end of shift: partial pallets
        build_pallet(lane, boxes, t)

    # ---- 8. blend plan for an 81CL ground beef order ----------------------------------
    rows = mes.db.execute("SELECT kind, SUM(net_kg), SUM(net_kg*cl)/SUM(net_kg) FROM combo GROUP BY kind").fetchall()
    cl = {k: round(c, 1) for k, _, c in rows}
    fat_kg, lean_kg = pearson_square(cl["FAT"], cl["LEAN"], 81.0, 1000.0)
    mes.publish(t, "Trim", "TRM-DMP-01", "BlendPlan", "ORDER-81CL",
                {"fat_kg": fat_kg, "lean_kg": lean_kg, "check_CL": blended_cl([(fat_kg, cl["FAT"]), (lean_kg, cl["LEAN"])])})
    mes.db.commit()
    return mes


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--carcasses", type=int, default=40)
    p.add_argument("--db", default="plant.db")
    a = p.parse_args()
    mes = run(a.carcasses, Path(a.db))
    for row in mes.db.execute("SELECT type, COUNT(*) FROM event GROUP BY type ORDER BY 2 DESC"):
        print(f"{row[0]:16} {row[1]}")


if __name__ == "__main__":
    main()
