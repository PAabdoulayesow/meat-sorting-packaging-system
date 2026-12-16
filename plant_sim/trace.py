"""Traceability queries (recall simulation).

    python -m plant_sim.trace --db plant.db --box 000125
    python -m plant_sim.trace --db plant.db --carcass C2612160007
"""
from __future__ import annotations

import argparse
import sqlite3


def backward(db: sqlite3.Connection, serial: str) -> dict:
    """Box -> lot -> carcasses -> animal tags (what went into this box)."""
    b = db.execute("SELECT serial, lot, product, net_g, pallet FROM box WHERE serial=?", (serial,)).fetchone()
    if not b:
        return {}
    carcasses = db.execute("SELECT c.carcass_id, c.animal_tag FROM lot_carcass lc JOIN carcass_in c "
                           "ON c.carcass_id = lc.carcass_id WHERE lc.lot=? ORDER BY 1", (b[1],)).fetchall()
    customer = db.execute("SELECT customer FROM pallet WHERE sscc=?", (b[4],)).fetchone()
    return {"box": b[0], "lot": b[1], "product": b[2], "net_kg": b[3] / 1000, "pallet": b[4],
            "customer": customer[0] if customer else None, "carcasses": carcasses}


def forward(db: sqlite3.Connection, carcass_id: str) -> dict:
    """Carcass -> every lot, box, pallet and customer it may be in (recall scope)."""
    rows = db.execute("""SELECT b.lot, b.serial, b.product, b.pallet, p.customer
                         FROM lot_carcass lc JOIN box b ON b.lot = lc.lot
                         LEFT JOIN pallet p ON p.sscc = b.pallet
                         WHERE lc.carcass_id = ? AND b.md_result = 'PASS' ORDER BY b.serial""",
                      (carcass_id,)).fetchall()
    return {"carcass": carcass_id, "lots": sorted({r[0] for r in rows}), "boxes": len(rows),
            "pallets": sorted({r[3] for r in rows if r[3]}), "customers": sorted({r[4] for r in rows if r[4]})}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--db", default="plant.db")
    p.add_argument("--box")
    p.add_argument("--carcass")
    a = p.parse_args()
    db = sqlite3.connect(a.db)
    if a.box:
        print(backward(db, a.box))
    if a.carcass:
        print(forward(db, a.carcass))


if __name__ == "__main__":
    main()
