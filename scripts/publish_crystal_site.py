#!/usr/bin/env python3
"""Copy the self-contained crystal viewer to the GitHub Pages publishing folder."""
from pathlib import Path
import hashlib

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "visualizations/crystal_v11/LiMgAlO2B2_S2.html"
DESTINATION = ROOT / "docs/index.html"


def main():
    html = SOURCE.read_bytes()
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    DESTINATION.write_bytes(html)
    (DESTINATION.parent / ".nojekyll").write_text("")
    print(f"Published byte-identical viewer to {DESTINATION.relative_to(ROOT)}")
    print(f"SHA-256: {hashlib.sha256(html).hexdigest()}")


if __name__ == "__main__":
    main()
