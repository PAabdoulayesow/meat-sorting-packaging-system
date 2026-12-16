-- MES / traceability data warehouse (SQLite here; same model on SQL Server)
-- Chain: carcass (from upstream slaughter system) -> graded cut -> production lot -> box -> pallet
CREATE TABLE IF NOT EXISTS carcass_in (       -- interface table filled from the client's slaughter/ERP system
    carcass_id TEXT PRIMARY KEY,
    animal_tag TEXT NOT NULL,                 -- 15-digit ISO 11784 RFID ear tag
    hot_kg     REAL NOT NULL,
    received   TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS cut_grading (      -- FAB-VIS-01, one row per graded rib/loin piece
    piece_id     TEXT PRIMARY KEY,
    carcass_id   TEXT NOT NULL REFERENCES carcass_in(carcass_id),
    ts           TEXT NOT NULL,
    area_cm2     REAL NOT NULL,
    marbling_pct REAL NOT NULL,
    grade        TEXT NOT NULL,
    vision_ok    INTEGER NOT NULL             -- 0 = no valid measurement -> manual grading lane
);
CREATE TABLE IF NOT EXISTS prod_lot (
    lot      TEXT PRIMARY KEY,                -- e.g. L261216-AAA : production day + grade
    day      TEXT NOT NULL,
    grade    TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS lot_carcass (      -- many-to-many: lot-based traceability
    lot        TEXT NOT NULL REFERENCES prod_lot(lot),
    carcass_id TEXT NOT NULL REFERENCES carcass_in(carcass_id),
    PRIMARY KEY (lot, carcass_id)
);
CREATE TABLE IF NOT EXISTS box (
    serial     TEXT PRIMARY KEY,
    lot        TEXT NOT NULL REFERENCES prod_lot(lot),
    product    TEXT NOT NULL,
    gtin       TEXT NOT NULL,
    net_g      INTEGER NOT NULL,
    packed_ts  TEXT NOT NULL,
    md_result  TEXT NOT NULL,                 -- PK1-MD-01 PASS / REJECT
    label_vis  TEXT NOT NULL,                 -- PK1-VIS-01 PASS / RELABEL
    lane       INTEGER,                       -- SRT sortation lane
    pallet     TEXT,
    label      TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS combo (            -- trim combos measured by TRM-XR-01
    combo_id TEXT PRIMARY KEY,
    lot      TEXT NOT NULL,
    kind     TEXT NOT NULL,                   -- LEAN / FAT trim
    net_kg   REAL NOT NULL,                   -- TRM-SC-03
    cl       REAL NOT NULL                    -- chemical lean %
);
CREATE TABLE IF NOT EXISTS pallet (
    sscc     TEXT PRIMARY KEY,
    lane     INTEGER NOT NULL,
    boxes    INTEGER NOT NULL,
    net_g    INTEGER NOT NULL,
    built_ts TEXT NOT NULL,
    customer TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS event (            -- every message exchanged between stations and the MES
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    ts        TEXT NOT NULL,
    area      TEXT NOT NULL,
    equipment TEXT NOT NULL,
    type      TEXT NOT NULL,
    ref       TEXT,
    payload   TEXT NOT NULL                   -- JSON
);
