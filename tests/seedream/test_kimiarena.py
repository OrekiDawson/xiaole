"""离线验证 KimiArena 请求；不使用真实凭据或网络。"""

import base64
from pathlib import Path
import sys
import unittest

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "seedream"))
import ark_image as image


class KimiArenaTest(unittest.TestCase):
    def setUp(self):
        self.root = image.project_root()
        self.prompt = "改动：修正护罩。\n保留：角色和车身。"
        ride = self.root / "创作归档/摇摇车"
        self.refs = [("edit", ride / "kiddie-ride-d2-original.png"),
                     ("prop", self.root / "source/摇摇车/鲸鱼款结构参考/kiddie-ride-d2-structure-r2.png")]
        self.endpoint = "https://kimiarena.com/v1/images/edits"

    def test_ark_default(self):
        payload, refs = image.prepare("character", self.prompt, self.refs, self.root)
        self.assertEqual(payload["model"], image.MODEL)
        self.assertEqual(payload["response_format"], "b64_json")
        self.assertEqual([r["role"] for r in refs], ["identity", "edit", "prop"])

    def test_requires_edit_and_prop(self):
        for refs in (self.refs[:1], self.refs[1:]):
            with self.assertRaises(image.SafeError):
                image.prepare("character", self.prompt, refs, self.root, "kimiarena")

    def test_edit_multipart_and_identity_order(self):
        payload, refs = image.prepare("character", self.prompt, self.refs, self.root, "kimiarena")
        self.assertEqual([r["role"] for r in refs], ["edit", "identity", "prop"])
        self.assertIn("只以图 2 为准", payload["prompt"])
        self.assertEqual(refs[1]["sha256"], image.BASELINE_SHA256)
        calls = []

        def handle(request):
            calls.append(request)
            self.assertEqual(request.method, "POST")
            self.assertEqual(str(request.url), self.endpoint)
            body = request.read()
            self.assertEqual(body.count(b'name="image[]"'), 3)
            self.assertLess(body.index(b'kiddie-ride-d2-original.png'), body.index('小乐全身正式原画.png'.encode('utf-8')))
            self.assertIn(b'gpt-image-2', body)
            self.assertNotIn(b'response_format', body)
            return httpx.Response(200, json={"data": [{"b64_json": base64.b64encode(b"test").decode()}]})

        self.assertEqual(image.kimiarena_edit(payload, refs, self.endpoint, "mock-credential", httpx.MockTransport(handle)), b"test")
        self.assertEqual(len(calls), 1)

    def test_no_redirect_or_retry(self):
        payload, refs = image.prepare("assets", self.prompt, self.refs[:1], self.root, "kimiarena")
        for status in (307, 403, 429):
            calls = []

            def handle(request):
                calls.append(request)
                return httpx.Response(status, headers={"location": "https://example.invalid/"})

            with self.assertRaisesRegex(image.SafeError, f"HTTP {status}"):
                image.kimiarena_edit(payload, refs, self.endpoint, "mock-credential", httpx.MockTransport(handle))
            self.assertEqual(len(calls), 1)


if __name__ == "__main__":
    unittest.main()
