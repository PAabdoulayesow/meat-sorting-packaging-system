"""GS1 identifiers used along the plant: GTIN-14 for boxes, SSCC-18 for pallets."""
from __future__ import annotations

from datetime import date

COMPANY_PREFIX = "0628000"        # fictional GS1 Canada company prefix (7 digits)


def check_digit(digits: str) -> int:
    total = sum(int(c) * (3 if i % 2 == 0 else 1) for i, c in enumerate(reversed(digits)))
    return (10 - total % 10) % 10


def gtin14(item_ref: str, indicator: str = "1") -> str:
    """indicator 1..8 = packaging level, 9 = variable measure trade item (catch weight)."""
    body = indicator + COMPANY_PREFIX + item_ref.zfill(12 - len(COMPANY_PREFIX))
    return body + str(check_digit(body))


def sscc18(serial: int, extension: str = "0") -> str:
    body = extension + COMPANY_PREFIX + str(serial).zfill(16 - len(COMPANY_PREFIX))
    return body + str(check_digit(body))


def box_label(gtin: str, net_g: int, pack: date, serial: str, lot: str) -> str:
    """(01) GTIN (3102) net kg 2 dec (13) pack date (10) lot (21) serial — HRI form."""
    return f"(01){gtin}(3102){round(net_g / 10):06d}(13){pack:%y%m%d}(10){lot}(21){serial}"


def pallet_label(sscc: str, boxes: int, net_g: int) -> str:
    return f"(00){sscc}(37){boxes}(3102){round(net_g / 10):06d}"
