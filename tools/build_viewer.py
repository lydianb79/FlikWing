#!/usr/bin/env python3
"""Build preview/index.html (interactive assembly viewer) from out/parts.json + out/hardware.json.

Run after cad/flikwing.py and tools/hardware.py:   .venv/bin/python tools/build_viewer.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "cad"))
import massprops as MP  # noqa: E402

PACK = MP.P.REF_PACK


def main():
    with open(os.path.join(ROOT, "out", "parts.json")) as f:
        data = json.load(f)
    with open(os.path.join(ROOT, "out", "hardware.json")) as f:
        hw = json.load(f)
    mass = MP.compute(data)
    pk = next(p for p in mass["packs"] if p["name"] == PACK)
    mass.update(total=pk["auw"], wing_loading=pk["loading"], pack=PACK)
    payload = dict(geo=data["geo"], mass=mass, parts=[p for p in data["parts"] if "optional" not in p["name"]] + hw)
    with open(os.path.join(ROOT, "tools", "assembly_template.html")) as f:
        html = f.read()
    html = html.replace("/*DATA*/null", json.dumps(payload, separators=(",", ":"), ensure_ascii=False))
    os.makedirs(os.path.join(ROOT, "preview"), exist_ok=True)
    with open(os.path.join(ROOT, "preview", "index.html"), "w") as f:
        f.write(html)
    print("preview/index.html  %.1f MB" % (len(html) / 1e6))


if __name__ == "__main__":
    main()
