"""Reads blender/dimensions.json. A figure is {"value","confidence",...}; D.v() unwraps it."""
import json
from pathlib import Path

RANK = {"measured": 0, "derived": 1, "approximate": 2}


class Dims:
    def __init__(self, path: Path):
        self.data = json.loads(path.read_text())

    def node(self, path):
        cur = self.data
        for key in path.split("."):
            cur = cur[int(key)] if isinstance(cur, list) else cur[key]
            # Figures that wrap a list or dict are transparent to further lookups.
            if isinstance(cur, dict) and "value" in cur and "confidence" in cur and path.split(".")[-1] != key:
                cur = cur["value"]
        return cur

    def v(self, path):
        return self._unwrap(self.node(path))

    def _unwrap(self, x):
        if isinstance(x, dict):
            if "value" in x and "confidence" in x:
                return x["value"]
            return {k: self._unwrap(y) for k, y in x.items()}
        if isinstance(x, list):
            return [self._unwrap(y) for y in x]
        return x

    def conf(self, *paths, floor="measured"):
        """Weakest confidence among the figures at these paths (every figure below a group counts)."""
        worst = floor

        def walk(x):
            nonlocal worst
            if isinstance(x, dict):
                c = x.get("confidence")
                if c in RANK and RANK[c] > RANK[worst]:
                    worst = c
                for y in x.values():
                    walk(y)
            elif isinstance(x, list):
                for y in x:
                    walk(y)

        for p in paths:
            walk(self.node(p))
        return worst
