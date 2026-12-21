from __future__ import annotations

import csv
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any, List, Tuple

from .colours import C, clr
from .ui import err, nfo, ok

def ask_save_output(data: Any, module_name: str, label: str = ""):
    print()
    print(clr("  ╔═══════════════════════════════════════╗", C.TEAL))
    print(clr("  ║       💾  Save Results                ║", C.TEAL + C.BOLD))
    print(clr("  ╠═══════════════════════════════════════╣", C.TEAL))
    print(clr("  ║  [1]  Text file      (.txt)           ║", C.WHITE))
    print(clr("  ║  [2]  JSON file      (.json)          ║", C.WHITE))
    print(clr("  ║  [3]  CSV file       (.csv)           ║", C.WHITE))
    print(clr("  ║  [4]  All formats                     ║", C.WHITE))
    print(clr("  ║  [5]  Skip / No save                  ║", C.DIM))
    print(clr("  ╚═══════════════════════════════════════╝", C.TEAL))
    print()

    fmt = input(clr("  [?] Choose format [1-5]: ", C.YELLOW)).strip()
    if fmt == "5" or not fmt:
        nfo("Results not saved.")
        return

    default_dir = Path.home() / "oshield_results"
    dir_input = input(clr(f"  [?] Output directory [{default_dir}]: ", C.YELLOW)).strip()
    out_dir = Path(dir_input) if dir_input else default_dir
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        err(f"Cannot create directory: {e}")
        return

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_label = re.sub(r"[^a-zA-Z0-9_\-]", "_", label or module_name)
    base = f"{module_name}_{safe_label}_{stamp}"
    saved = []

    if fmt in ("1", "4"):
        p = out_dir / f"{base}.txt"
        try:
            with open(p, "a", encoding="utf-8") as f:
                f.write(f"{'═'*70}\n")
                f.write(f"OShield — {module_name.upper()}\n")
                f.write(f"Generated : {datetime.now()}\n")
                f.write(f"{'═'*70}\n\n")
                _write_dict_txt(f, data)
                f.write(f"\n{'─'*70}\n\n")
            saved.append(str(p))
        except Exception as e:
            err(f"TXT save failed: {e}")

    if fmt in ("2", "4"):
        p = out_dir / f"{base}.json"
        try:
            with open(p, "w", encoding="utf-8") as f:
                json.dump({
                    "tool": "OShield", "version": "1.0",
                    "module": module_name, "generated": datetime.now().isoformat(),
                    "data": _make_serial(data)
                }, f, indent=2, ensure_ascii=False)
            saved.append(str(p))
        except Exception as e:
            err(f"JSON save failed: {e}")

    if fmt in ("3", "4"):
        p = out_dir / f"{base}.csv"
        try:
            rows = _flatten_rows(data)
            with open(p, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["Module", "Timestamp", "Key", "Value"])
                ts = datetime.now().isoformat()
                for k, v in rows:
                    writer.writerow([module_name, ts, k, v])
            saved.append(str(p))
        except Exception as e:
            err(f"CSV save failed: {e}")

    for p in saved:
        ok(f"Saved → {p}")

def _write_dict_txt(f, d, indent=0):
    prefix = "  " * indent
    if isinstance(d, dict):
        for k, v in d.items():
            if isinstance(v, (dict, list)):
                f.write(f"{prefix}{k}:\n")
                _write_dict_txt(f, v, indent + 1)
            else:
                f.write(f"{prefix}{k:<28}: {v}\n")
    elif isinstance(d, list):
        for item in d:
            if isinstance(item, dict):
                _write_dict_txt(f, item, indent)
                f.write("\n")
            else:
                f.write(f"{prefix}  • {item}\n")

def _make_serial(obj):
    if isinstance(obj, dict):
        return {k: _make_serial(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_make_serial(i) for i in obj]
    if isinstance(obj, datetime):
        return obj.isoformat()
    if isinstance(obj, (str, int, float, bool, type(None))):
        return obj
    return str(obj)

def _flatten_rows(d, prefix="") -> List[Tuple[str, str]]:
    rows = []
    if isinstance(d, dict):
        for k, v in d.items():
            full = f"{prefix}.{k}" if prefix else k
            if isinstance(v, (dict, list)):
                rows.extend(_flatten_rows(v, full))
            else:
                rows.append((full, str(v)))
    elif isinstance(d, list):
        for i, item in enumerate(d):
            rows.extend(_flatten_rows(item, f"{prefix}[{i}]"))
    else:
        rows.append((prefix, str(d)))
    return rows
