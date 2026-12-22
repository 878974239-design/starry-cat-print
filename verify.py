"""Audit the exported inspection report. No meshing software required."""
from itertools import combinations
import json
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check(data):
    parts = data["parts"]
    require(len(parts) == 7, "Expected seven parts")
    for name, part in parts.items():
        require(part["signed_volume_mm3"] > 0 and part["shells"] == 1, name)
        require(part["open_or_misoriented_edges"] == 0, name)
        require(part["non_adjacent_intersections"] == 0, name)
        require(part["triangles"] > 0, name)
    bounds = [part["bbox_mm"] for part in parts.values()]
    size = [round(max(b[i+3] for b in bounds) - min(b[i] for b in bounds), 2)
            for i in range(3)]
    require(size == [40.79, 43.66, 50.0], "Unexpected assembly dimensions")
    expected = {frozenset(pair) for pair in combinations(parts, 2)}
    for a, b, gap, overlap in data["pairs"]:
        pair = frozenset([a, b])
        require(pair in expected, "Repeated or unknown pair")
        expected.remove(pair)
        require(overlap == 0 and gap >= 0, f"Overlap: {a}/{b}")
    require(not expected, "Missing pairs")
    paths = data["paths"]
    require(set(paths) == set(parts) - {"01_Milk_Cat"}, "Missing insertion path")
    for name, path in paths.items():
        require(path["insertion_direction"] == "+Y", name)
        require(path["samples"] == 49 and path["stroke_mm"] == 12, name)
        require(path["max_collision_mm3"] == 0, name)
    return {"size_mm": size, "triangles": sum(p["triangles"] for p in parts.values()),
            "pairs": len(data["pairs"]), "sampled_poses": sum(p["samples"] for p in paths.values())}


if __name__ == "__main__":
    source = Path(__file__).with_name("inspection.json")
    print(check(json.loads(source.read_text(encoding="utf-8"))))
