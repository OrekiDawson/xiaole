"""只用本地数据验证参考图装配与生成记录，不访问方舟。"""

import base64
from hashlib import sha256
import io
import json
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "ark_image.py"
if not SCRIPT.is_file():
    SCRIPT = HERE.parents[1] / "tools" / "seedream" / "ark_image.py"
SCRIPT_MODULE = runpy.run_path(str(SCRIPT), run_name="offline_test")
main = SCRIPT_MODULE["main"]
prepare = SCRIPT_MODULE["prepare"]
SafeError = SCRIPT_MODULE["SafeError"]
PROMPT = "改动：展开歌本。\n保留：与正式原画为同一角色。"
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aS2cAAAAASUVORK5CYII=")


class ArkImageOfflineTest(unittest.TestCase):
    def setUp(self):
        savedir = TemporaryDirectory()
        self.addCleanup(savedir.cleanup)
        self.root = Path(savedir.name).resolve()
        self.baseline = self.root / SCRIPT_MODULE["BASELINE_PATH"]
        self.baseline.parent.mkdir(parents=True)
        self.baseline.write_bytes(PNG)
        self.prop = self.root / "prop.png"
        self.prop.write_bytes(PNG + b"test reference")
        self.addCleanup(patch.stopall)
        patch.dict(main.__globals__, {"BASELINE_SHA256": sha256(PNG).hexdigest()}).start()

    def test_character_adds_anchor_first_and_preserves_reference_order(self):
        payload, refs = prepare("character", PROMPT, [("prop", self.prop)], self.root)
        self.assertEqual([r["role"] for r in refs], ["identity", "prop"])
        self.assertEqual(refs[0]["baseline_id"], "HEAD-ARK55-01")
        self.assertEqual(base64.b64decode(payload["image"][0].split(",", 1)[1]), PNG)
        self.assertEqual(refs[1]["sha256"], sha256(self.prop.read_bytes()).hexdigest())
        self.assertNotIn("sequential_image_generation", payload)

    def test_character_single_reference_is_anchor_string(self):
        payload, refs = prepare("character", PROMPT, [], self.root)
        self.assertIsInstance(payload["image"], str)
        self.assertEqual(len(refs), 1)

    def test_character_rejects_missing_or_modified_anchor(self):
        self.baseline.unlink()
        with self.assertRaises(SafeError):
            prepare("character", PROMPT, [("edit", self.prop)], self.root)
        self.baseline.write_bytes(PNG + b"changed")
        with self.assertRaises(SafeError):
            prepare("character", PROMPT, [], self.root)

    def test_rejects_implicit_changes_invalid_limits_and_duplicate_references(self):
        for prompt, refs in [("改动：\n保留：保持头部。", []),
                             (PROMPT, [("prop", self.prop)] * 4),
                             (PROMPT, [("edit", self.prop)] * 2),
                             (PROMPT, [("prop", self.prop)] * 2)]:
            with self.subTest(prompt=prompt, refs=refs), self.assertRaises(SafeError):
                prepare("character", prompt, refs, self.root)

    def test_assets_allows_text_only_but_rejects_character_anchor(self):
        payload, refs = prepare("assets", "独立玩具。", [], self.root)
        self.assertNotIn("image", payload)
        self.assertFalse(refs)
        with self.assertRaises(SafeError):
            prepare("assets", "独立玩具。", [("pose", self.baseline)], self.root)

    def test_mocked_image_and_receipt_no_credentials_or_image_payload(self):
        out = self.root / "out"
        prompt_file = self.root / "prompt.txt"
        prompt_file.write_text(PROMPT, encoding="utf-8")
        args = [str(SCRIPT), "--scope", "character", "--prompt", str(prompt_file), "--name", "mock-proof"]
        received = []

        def mock_generate(payload, _key):
            received.append(payload)
            return PNG

        with patch.dict(main.__globals__, {"project_root": lambda: self.root, "output_dir": lambda _: out,
                    "generate": mock_generate, "configured_key": lambda: "unit-test-secret-not-for-receipt",
                    "version": lambda _: "unit-test"}), patch("sys.stdout", new_callable=io.StringIO):
            with patch.object(sys, "argv", args):
                main()
            self.assertFalse(received)
            self.assertFalse(out.exists())
            with patch.object(sys, "argv", args + ["--execute"]):
                main()
                with self.assertRaises(SafeError):
                    main()

        png = out / "mock-proof.png"
        raw = png.with_suffix(".json").read_text(encoding="utf-8")
        record = json.loads(raw)
        self.assertEqual(len(received), 1)
        self.assertEqual(record["request"], {k: v for k, v in received[0].items() if k != "image"})
        self.assertEqual(record["output"]["sha256"], sha256(png.read_bytes()).hexdigest())
        self.assertEqual(record["references"][0]["repo_path"], SCRIPT_MODULE["BASELINE_PATH"].as_posix())
        self.assertNotIn("unit-test-secret-not-for-receipt", raw)
        self.assertNotIn("data:image/", raw)
        self.assertNotIn(str(self.root), raw)


if __name__ == "__main__":
    unittest.main()
