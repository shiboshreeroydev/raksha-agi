#!/usr/bin/env python3
"""Validate notebook JSON and compile every code cell."""
import json, sys
from pathlib import Path
p = Path(sys.argv[1]) if len(sys.argv) > 1 else \
    Path(__file__).resolve().parent.parent / "raksha-agi-train.ipynb"
nb = json.loads(p.read_text(encoding="utf-8"))
code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
for i, c in enumerate(code_cells):
    src = "".join(c["source"])
    compile(src, f"<cell {i}>", "exec")
print(f"notebook OK: {len(nb['cells'])} cells, {len(code_cells)} code cells compile")
