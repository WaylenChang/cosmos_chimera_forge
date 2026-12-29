"""Pair the two archived mining captures and measure final drawn material."""

import json
import numpy as np
from cloth156 import src, dst, digest


def load(folder):
    info = json.loads((folder / "served.json").read_bytes())
    if info["studio.js"] != digest(folder.parent / "studio.js"):
        raise ValueError("Player drift")
    return json.loads((folder / "result.json").read_bytes())


def main():
    old = load(src / "settle")
    new = load(dst / "layer")

    def field(c, key):
        return np.array([r[key] for r in c["results"]])

    np.testing.assert_array_equal(field(old, "bones"), field(new, "bones"))
    if len(new["results"]) != 61:
        raise ValueError("Missing hold")

    def length(a):
        return np.linalg.norm(np.diff(a, axis=-2), axis=-1).sum(-1) * 1000

    for data in (old, new):
        p = field(data, "points")
        print(
            "rim mm",
            np.max(abs(length(p) - length(data["bind"]))),
            "arm samples",
            sum(len(h) for r in data["results"] for h in r["hits"]),
        )
        print(
            "peak tip from rest mm",
            np.linalg.norm(p[18:, :, -1] - p[-1, :, -1], axis=-1).max() * 1000,
        )
        print(
            "last step mm",
            np.linalg.norm(p[-2, :, -1] - p[-1, :, -1], axis=-1).max() * 1000,
        )
    print(
        "gap delta to 155 mm", abs(field(old, "gap") - field(new, "gap")).max() * 1000
    )
    page = [
        '<!doctype html><meta charset="utf-8"><title>雨森 155 / 156</title><style>body{background:#172231;color:#eef2f6;font:16px system-ui;max-width:1020px;margin:auto}section{display:grid;grid-template-columns:6em 1fr 1fr 1fr;align-items:center}img{width:100%}h2{border-top:1px solid #456;padding-top:1em}b{color:#f4ca79}</style><h1>雨森 · 採礦停手對照</h1><p>第 18 步停手，之後保持姿勢 42 步。上排為原版，下排為候選版。每張均為原展示間截圖。</p>'
    ]
    for j in (0, 8, 15, 18, 20, 24, 28, 34, 45, 60):
        page.append(f"<h2>第 {j} 步</h2>")
        for group in ((0, 7, 10), (11, 12, 13), (14, 1, 2)):
            for label, data in [("155", old), ("156", new)]:
                page.append(f"<section><b>{label}</b>")
                for i in group:
                    image = data["pictures"][str(j)][i]
                    if not image.startswith("data:image/jpeg;base64,"):
                        raise ValueError("Invalid capture")
                    page.append(f'<img loading="lazy" src="{image}">')
                page.append("</section>")
    (dst / "layer" / "compare.html").write_text("".join(page), encoding="utf8")


if __name__ == "__main__":
    main()
