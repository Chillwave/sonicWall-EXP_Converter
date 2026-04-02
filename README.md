# SonicWall EXP Converter

Converts SonicWall `.exp` backup files into plain readable text.

`.exp` files are base64 encoded blobs that are unreadable without decoding.

## Zero trust

Do not use online file converters or decoders with `.exp` files. Firewall configs contain sensitive data including credentials, network topology, and security policies. There is no way to verify how an online service handles uploaded files or whether they are stored and logged. Always decode locally with this tool.

---

## Files

| File | Purpose |
|------|---------|
| `sw_decode.py` | Core decode library |
| `exp2txt.py` | CLI converter |

**Requirements:** Python 3.10+, no third party packages.

---

## Usage

```bash
# Single file
python3 exp2txt.py firewall.exp

# Specific output directory
python3 exp2txt.py firewall.exp -o ./decoded/

# Batch
python3 exp2txt.py *.exp

# Recursive folder scan
python3 exp2txt.py /path/to/configs/ -r
```

---

## Output

Each `.exp` produces a `.txt` with all config fields as plain `key=value` lines:

```
serialNumber=0040XXXXXXXX
firewallName=Branch-Office-FW
shortProdName=TZ 470
buildNum=7.0.1-5161-R6164
...
```

Terminal summary per file:
```
  ✓ firewall.exp  →  firewall.txt  [ORGNAME-SITE-FW1]
```

---

## Library Usage

```python
from pathlib import Path
from sw_decode import decode_exp, parse_exp, exp_filename

data = Path("firewall.exp").read_bytes()

fields = decode_exp(data)        # all fields as a dict
serial, name = parse_exp(data)   # serial number + friendly name
filename = exp_filename(data)    # reconstructed export filename
```

---

## Notes

- Fully offline, no network calls
- Friendly name resolves from `manualLicSummaryData` first, then `firewallName`, then serial
- Output is UTF-8 regardless of source encoding
