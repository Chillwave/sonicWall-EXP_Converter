"""
sw_decode.py
Decode SonicWall .exp backup files and extract device identity fields.

Format: base64-encoded URL query string (key=value pairs delimited by &).
The trailing && marks end-of-file and is stripped before decoding.
Values are URL-encoded (e.g. TZ%20470 -> TZ 470).
"""

import base64
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote_plus


def decode_exp(data: bytes) -> dict[str, str]:
    """
    Decode raw .exp bytes into a dict of {key: value}.
    Values are fully URL-decoded and human-readable.
    """
    raw_str = base64.b64decode(data.rstrip(b"&")).decode("latin-1", errors="replace")
    result  = {}
    for pair in raw_str.split("&"):
        if "=" in pair:
            k, _, v = pair.partition("=")
            result[k.strip()] = unquote_plus(v)
    return result


def decode_exp_text(data: bytes) -> str:
    """Return the decoded config as a human-readable key=value text block."""
    return "\n".join(f"{k}={v}" for k, v in decode_exp(data).items())


def parse_exp(data: bytes) -> tuple[str, str]:
    """
    Return (serial_number, friendly_name) from the decoded config.
    Prefers "friendly-name" from manualLicSummaryData (e.g. "ORGNAME-SITE-FW1")
    over firewallName.
    """
    import json as _json

    fields = decode_exp(data)
    serial = fields.get("serialNumber", "").strip().upper()

    # manualLicSummaryData is stored as a plain JSON string in the EXP
    friendly = ""
    lic_raw = fields.get("manualLicSummaryData", "")
    if lic_raw:
        try:
            friendly = _json.loads(lic_raw).get("data", {}).get("friendly-name", "").strip()
        except Exception:
            pass

    name = friendly or fields.get("firewallName", "").strip()
    return serial, name


def exp_filename(data: bytes, timestamp: str | None = None) -> str:
    """
    Build the webui-style export filename from config fields.
    Format: sonicwall-{shortProdName}-SonicOS {buildNum}-{timestamp}.exp
    e.g.    sonicwall-TZ 470-SonicOS 7.0.1-5161-R6164-20250101_120000.exp
    """
    if timestamp is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    fields = decode_exp(data)
    prod   = fields.get("shortProdName", "").strip()
    build  = fields.get("buildNum", "").strip()
    return f"sonicwall-{prod}-SonicOS {build}-{timestamp}.exp" if prod and build \
           else f"{timestamp}.exp"


def save_decoded(exp_path: Path, out_dir: Path) -> Path:
    """Decode an .exp and write a human-readable .txt. Returns the txt path."""
    txt_path = out_dir / (exp_path.stem + ".txt")
    txt_path.write_text(decode_exp_text(exp_path.read_bytes()), encoding="utf-8")
    return txt_path


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python3 sw_decode.py <file.exp> [output_dir]")
        sys.exit(1)
    exp  = Path(sys.argv[1])
    odir = Path(sys.argv[2]) if len(sys.argv) > 2 else exp.parent
    txt  = save_decoded(exp, odir)
    serial, name = parse_exp(exp.read_bytes())
    print(f"Decoded  -> {txt}")
    print(f"Serial   : {serial or '(not found)'}")
    print(f"Name     : {name   or '(not found)'}")
    print(f"Filename : {exp_filename(exp.read_bytes())}")
