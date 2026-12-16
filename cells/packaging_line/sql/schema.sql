-- Historian schema (SQLite here; same tables work on SQL Server with minor type changes)
CREATE TABLE IF NOT EXISTS box_log (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    ts      TEXT    NOT NULL,          -- ISO timestamp
    recipe  INTEGER NOT NULL,
    result  TEXT    NOT NULL,          -- ACCEPT / UNDER / OVER / UNSTABLE
    net_g   INTEGER NOT NULL,
    serial  INTEGER                    -- GS1 (21) serial printed on the label
);

CREATE TABLE IF NOT EXISTS metal_reject (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    ts      TEXT    NOT NULL,
    recipe  INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS alarm_log (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    ts       TEXT NOT NULL,
    tag      TEXT NOT NULL,
    message  TEXT NOT NULL,
    priority TEXT NOT NULL,            -- CRITICAL / HIGH / MEDIUM / LOW
    state    TEXT NOT NULL             -- ACTIVE / CLEARED (ACK done on HMI)
);

-- HACCP record: metal detector verification tests (filled by QA / maintenance)
CREATE TABLE IF NOT EXISTS md_verification (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ts          TEXT NOT NULL,
    operator    TEXT NOT NULL,
    fe_mm       REAL NOT NULL,         -- test piece sizes per the plant HACCP plan
    nfe_mm      REAL NOT NULL,
    ss_mm       REAL NOT NULL,
    fe_ok       INTEGER NOT NULL,      -- 1 = detected AND rejected AND confirmed
    nfe_ok      INTEGER NOT NULL,
    ss_ok       INTEGER NOT NULL,
    corrective_action TEXT             -- required when any test fails
);

-- Maintenance: calibration of the checkweigher with certified test weights
CREATE TABLE IF NOT EXISTS scale_calibration (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ts          TEXT NOT NULL,
    technician  TEXT NOT NULL,
    test_mass_g INTEGER NOT NULL,
    as_found_g  INTEGER NOT NULL,
    as_left_g   INTEGER NOT NULL,
    tolerance_g INTEGER NOT NULL,
    pass        INTEGER NOT NULL,
    weight_cert TEXT                   -- certificate number of the test weight set
);
