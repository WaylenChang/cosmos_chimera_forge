"""Synthetic regressions for the face workflow. No character files required."""

import base64
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

import check_face_qa as qa

try:
    import numpy as np
    from face_band_scan import grid, measure, profiles, rebound
except ModuleNotFoundError as exc:
    if exc.name not in {"numpy", "scipy"}:
        raise
    np = None


@unittest.skipIf(np is None, "requires NumPy and SciPy")
class SectionTests(unittest.TestCase):
    def test_running_minimum_is_column_local(self):
        # A long shallow rise is visible even if no single step exceeds two degrees.
        rows = np.array([[5, 0], [2, -1], [3, -2], [4, -3], [5, -4]])
        np.testing.assert_array_equal(rebound(rows), [3, 0])

    def test_grid_refuses_a_partial_step(self):
        with self.assertRaises(ValueError):
            grid([0, 1], 0.3)

    def test_geometry_and_authored_normals_are_independent(self):
        # Two flat strips. The authored normal changes with height only on +X.
        heights = np.arange(5)
        depths = np.array([0.25, 0.75])
        points, normals, faces = [], [], []
        for side in (-1, 1):
            for y in heights:
                a = len(points)
                for z in (0, 1):
                    points.append((side, y, z))
                    normals.append((side, 0.5 if side == 1 and y == 2 else 0, 0))
                if y:
                    for f in ((a - 2, a, a + 1), (a - 2, a + 1, a - 1)):
                        faces.append(f if side == 1 else f[::-1])
        arrays = np.array(points, float), np.array(normals, float), np.array(faces)
        result = profiles(*arrays, heights, depths)
        plus = measure(result[1], depths, 0, 0)
        minus = measure(result[-1], depths, 0, 0)
        self.assertEqual(plus["geometry"]["max_deg"], 0)
        self.assertGreater(plus["authored"]["max_deg"], 25)
        self.assertEqual(minus["authored"]["max_deg"], 0)
        with self.assertRaisesRegex(ValueError, "coverage"):
            profiles(*arrays, heights, np.array([0.25, 2]))
        with self.assertRaisesRegex(ValueError, "coverage"):
            profiles(arrays[0] + (3, 0, 0), *arrays[1:], heights, depths)


def encode(data):
    return base64.b64encode(data).decode("ascii")


def packet(folder, role="chr_test", wrong_front=False, replace=None, r4=False):
    assets = {}
    for suffix in ("blend", "glb"):
        name = f"{role}.{suffix}"
        (folder / name).write_bytes(name.encode())
        assets["candidate/" + name] = qa.digest(name.encode())
    blend = assets[f"candidate/{role}.blend"]
    glb = assets[f"candidate/{role}.glb"]
    videos = [b"dialogue", b"lighting", b"actions"]
    hashes = [qa.digest(v) for v in videos]
    pair = ["parent", glb]
    records = {
        "qa/verification.json": dict(original=pair[0], candidate=glb),
        "qa/synced.json": dict(blend=blend),
        "qa/R3.json": dict(hashes=pair),
        "qa/dialog/summary.json": dict(sha=glb),
        "qa/light/light.json": dict(models=pair),
        "qa/action/index.json": dict(character=role, glbSha256=glb),
        "watchS3/report.json": dict(glb=glb, clips=[dict(mp4Sha256=h) for h in hashes]),
    }
    for view in ("front", "3quarter", "side"):
        value = "old" if wrong_front and view == "front" else glb
        records[f"reviewer/final_{view}.json"] = dict(character=role, model_sha256=value)
    turntable = ""
    if r4:
        records["qa/R4.json"] = records.pop("qa/R3.json")
        records["qa/exact4.json"] = dict(glb=glb, blend=blend)
        records["qa/rebound4.json"] = dict(hashes=pair)
        records["qa/action/paired.json"] = dict(glbSha256=glb, mp4Sha256=hashes[2])
        images = {key: [] for key in ("mesh", "GLB", "colour")}
        frames = []
        for angle in range(-100, 101, 2):
            digests = {}
            for kind in images:
                data = f"{kind}/{angle}".encode()
                images[kind].append("data:image/webp;base64," + encode(data))
                digests[kind] = qa.digest(data)
            frames.append([angle, digests])
        records["qa/angle.json"] = dict(sha=pair, frames=frames)
        turntable = f"<script>const set={json.dumps(images)}</script>"
    records.update(replace or {})
    files = {name: json.dumps(data).encode() for name, data in records.items()}
    bound = {name: qa.digest(data) for name, data in files.items()}
    bound.update(zip(qa.MEDIA, hashes))
    technical = json.dumps(dict(glb=glb, blend=blend, bound=bound, playback={})).encode()
    files["project/technical.json"] = technical
    card = json.dumps(dict(role=role, schema="compact-1", assets=assets, scope="motion",
                           proof=dict(technical=["technical.json", qa.digest(technical)],
                                      playback=["playback.mp4", hashes[0]]),
                           review=dict(playback=dict(result="pending", watched_1x=False))))
    files["project/review.json"] = card.encode()
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as z:
        for name, data in files.items():
            z.writestr(name, data)
    html = f'<script>const card={card},hashes={json.dumps(hashes)}</script>' + turntable
    html += "".join(f'<video src="data:video/mp4;base64,{encode(v)}"></video>' for v in videos)
    html += f'<a href="data:application/zip;base64,{encode(stream.getvalue())}"></a>'
    (folder / "QA.html").write_text(html, encoding="utf-8")
    return html


class PacketTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.html = packet(self.folder)

    def test_valid_bindings_do_not_sign_off_a_human(self):
        report = qa.verify("chr_test", self.folder)
        self.assertFalse(report["watch_flag"])
        self.assertEqual(report["recorded_playback"], "pending")

    def test_missing_page(self):
        (self.folder / "QA.html").unlink()
        with self.assertRaisesRegex(ValueError, "QA.html"):
            qa.verify("chr_test", self.folder)

    def test_another_role(self):
        packet(self.folder, "chr_other")
        with self.assertRaisesRegex(ValueError, "role"):
            qa.verify("chr_test", self.folder)

    def test_stale_model(self):
        (self.folder / "chr_test.glb").write_bytes(b"revised")
        with self.assertRaisesRegex(ValueError, "stale"):
            qa.verify("chr_test", self.folder)

    def test_rehashed_old_view(self):
        packet(self.folder, wrong_front=True)
        with self.assertRaisesRegex(ValueError, "front"):
            qa.verify("chr_test", self.folder)

    def test_unbound_turntable(self):
        html = self.html + "<script>const set={}</script>"
        (self.folder / "QA.html").write_text(html, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "turntable"):
            qa.verify("chr_test", self.folder)

    def test_r4_checks_off_sheet_frames_in_every_mode(self):
        html = packet(self.folder, r4=True)
        qa.verify("chr_test", self.folder)
        for kind in ("mesh", "GLB", "colour"):
            with self.subTest(kind=kind):
                stale = html.replace(encode(f"{kind}/64".encode()), encode(b"old"), 1)
                (self.folder / "QA.html").write_text(stale, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, f"{kind} at 64"):
                    qa.verify("chr_test", self.folder)

    def test_rehashed_stale_evidence(self):
        glb = qa.digest(b"chr_test.glb")
        for name, data, error in (
            ("qa/synced.json", dict(blend="old"), "editable"),
            ("qa/dialog/summary.json", dict(sha="old"), "dialogue"),
            ("qa/light/light.json", dict(models=["wrong parent", glb]), "light"),
            ("qa/action/index.json", dict(character="other", glbSha256=glb), "action"),
            ("watchS3/report.json", dict(glb=glb, clips=[dict(mp4Sha256="old")]), "playback"),
        ):
            with self.subTest(name=name):
                packet(self.folder, replace={name: data})
                with self.assertRaisesRegex(ValueError, error):
                    qa.verify("chr_test", self.folder)

    def test_old_witness_or_replaced_clip(self):
        for old, new in (("pending", "pass"), (encode(b"actions"), encode(b"stale"))):
            with self.subTest(old=old):
                page = self.html.replace(old, new, 1)
                (self.folder / "QA.html").write_text(page, encoding="utf-8")
                with self.assertRaises(ValueError):
                    qa.verify("chr_test", self.folder)
