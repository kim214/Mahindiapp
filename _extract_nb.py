import json
from pathlib import Path

nb = json.loads(Path("crop-disease-prediction-end-to-end.ipynb").read_text(encoding="utf-8"))
out = Path("_notebook_extract.txt")
lines = []
for i, cell in enumerate(nb["cells"]):
    src = "".join(cell.get("source", []))
    if src.strip():
        lines.append(f"--- CELL {i} ({cell['cell_type']}) ---")
        lines.append(src)
        lines.append("")
out.write_text("\n".join(lines), encoding="utf-8")
print("Wrote", out, "chars", out.stat().st_size)
