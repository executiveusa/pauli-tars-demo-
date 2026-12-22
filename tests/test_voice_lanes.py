"""No live providers: isolated data, mocks, fixed test values."""
import json
import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.request import Request, urlopen
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
DATA = tempfile.TemporaryDirectory()
os.environ.update(BARS_OPEN_LOCAL="1", BARS_DISABLE_HANDS="1", BARS_DATA_DIR=DATA.name)
import server as bars

class VoiceLanes(unittest.TestCase):
    def setUp(self):
        self.lane = bars.VOICE_LANE
    def tearDown(self):
        bars.set_voice_lane(self.lane)

    def test_local_endpoint_pinned_and_no_ssrf(self):
        for bad in ("https://localhost:3900", "http://169.254.169.254:3900", "http://localhost:3900/evil", "http://user@localhost:3900", "http://localhost:3900?x=1", "http://localhost:1234"):
            with patch.dict(os.environ, {"VOICESTUDIO_URL": bad}):
                self.assertIsNone(bars._voicestudio_endpoint())
        with patch.dict(os.environ, {"VOICESTUDIO_URL": "http://localhost:3900"}), patch.object(bars, "_voice_post", return_value=b"wav") as post:
            self.assertEqual(bars._voicestudio_tts("hello"), b"wav")
            self.assertEqual(post.call_args.args[0], "http://127.0.0.1:3900/v1/audio/speech")

    def test_selected_lane_and_demo_isolation(self):
        bars.set_voice_lane("voicestudio")
        with patch.object(bars, "_voicestudio_tts", return_value=b"local") as local, patch.object(bars, "_rime_tts", return_value=b"rime") as rime:
            self.assertEqual(bars.tts_bytes("hi", operator=True), (b"local", "audio/wav"))
            rime.assert_not_called()
            self.assertEqual(bars.tts_bytes("hi"), (b"rime", "audio/mpeg"))
            self.assertEqual(local.call_count,1)

    def test_selected_failure_falls_back_and_no_duplicate(self):
        bars.set_voice_lane("rime")
        with patch.object(bars, "_rime_tts", side_effect=RuntimeError("unavailable")) as rime, patch.dict(bars.CONFIG, {"el_key": ""}), patch.object(bars, "_groq_tts", return_value=b"groq"):
            self.assertEqual(bars.tts_bytes("hi", operator=True), (b"groq", "audio/wav"))
            self.assertEqual(rime.call_count,1)

    def test_grok_tts_and_secret_requests(self):
        with patch.dict(os.environ, {"XAI_API_KEY": "fake", "GROK_VOICE": "invalid"}), patch.object(bars, "PAID_MODE", True), patch.object(bars, "_voice_post", side_effect=[b"mp3", json.dumps({"value":"ephemeral-test","expires_at":1234567890}).encode()]) as post:
            self.assertEqual(bars._grok_tts("hi"), b"mp3")
            self.assertEqual(post.call_args.args[1]["voice_id"], "rex")
            token = bars.mint_grok_realtime()
            self.assertEqual(token["transport"], "websocket")
            self.assertEqual(token["value"], "ephemeral-test")
            self.assertEqual(token["expires_at"],1234567890)
            self.assertEqual(token["expires_in_requested"],60)
            self.assertNotIn("fake",json.dumps(token))
            self.assertEqual(post.call_args.args[1], {"expires_after":{"seconds":60}})

    def test_uncertain_paid_tts_never_falls_through(self):
        bars.set_voice_lane("grok")
        with patch.object(bars,"_grok_tts",side_effect=TimeoutError), patch.object(bars,"_rime_tts") as rime:
            self.assertEqual(bars.tts_bytes("hi",operator=True),(None,None))
            rime.assert_not_called()

    def test_new_paid_provider_mode_off(self):
        with patch.dict(os.environ, {"XAI_API_KEY": "fake"}), patch.object(bars, "PAID_MODE", False), patch.object(bars, "_voice_post") as post:
            self.assertIsNone(bars._grok_tts("hi"))
            with self.assertRaises(RuntimeError): bars.mint_grok_realtime()
            post.assert_not_called()
            bars.set_voice_lane("grok")
            self.assertFalse(bars.voice_lane_status()["ready"])

    def test_openai_stdlib_fallback(self):
        with patch.dict(bars.CONFIG, {"openai_key":"fake"}), patch.object(bars, "PAID_MODE", True), patch.dict(sys.modules, {"openai":None}), patch.object(bars,"_voice_post", return_value=b"mp3") as post:
            self.assertEqual(bars._openai_tts("hi"),b"mp3")
            self.assertEqual(post.call_args.args[1]["model"], "gpt-4o-mini-tts")

    def test_served_cockpit_and_static_copies_share_voice_controls(self):
        root = Path(__file__).resolve().parents[1]
        sources = [(root / path).read_text(encoding="utf-8") for path in
                   ("agent/index.html", "index.html", "static/index.html")]
        self.assertEqual(sources[1], sources[2])
        def voice_block(html):
            start = html.index("let voiceLaneState=")
            end = html.index('$("#setClose").onclick', start)
            return html[start:end]
        for html in sources:
            self.assertEqual(voice_block(html), voice_block(sources[0]))
            self.assertRegex(html, r'id="voiceLaneBtn"[^>]* hidden>')
            self.assertRegex(html, r'id="voiceLaneNote"[^>]* hidden>')
            self.assertRegex(html, r'id="voiceLaneSettings"[^>]* hidden>')
            self.assertIn('JSON.stringify({provider:"openai"})', html)
            self.assertIn('s.provider!=="openai"||s.transport!=="webrtc"', html)
        with patch.object(bars, "OPERATOR_TOKEN", "test-owner-token"):
            httpd = bars.ThreadingHTTPServer(("127.0.0.1", 0), bars.Handler)
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            try:
                for route in ("/agent", "/ops", "/index.html"):
                    url = f"http://127.0.0.1:{httpd.server_address[1]}{route}"
                    with urlopen(url, timeout=5) as response:
                        served = response.read().decode()
                        self.assertEqual(response.status, 200)
                        self.assertEqual(voice_block(served), voice_block(sources[0]))
            finally:
                httpd.shutdown(); httpd.server_close(); thread.join()

    def test_authenticated_api_and_bound_provider_gate(self):
        with patch.object(bars, "OPERATOR_TOKEN", "test-owner-token"):
            httpd = bars.ThreadingHTTPServer(("127.0.0.1",0), bars.Handler)
            th = threading.Thread(target=httpd.serve_forever, daemon=True);th.start()
            base = "http://127.0.0.1:"+str(httpd.server_address[1])
            def call(path, payload=None, auth=False):
                headers={"Content-Type":"application/json"}
                if auth: headers["Authorization"]="Bearer test-owner-token"
                try:
                    with urlopen(Request(base+path, None if payload is None else json.dumps(payload).encode(), headers),timeout=5) as res:
                        return res.status,json.loads(res.read())
                except HTTPError as e: return e.code,json.loads(e.read())
            try:
                self.assertEqual(call("/api/voice_lane")[0],401)
                self.assertEqual(call("/api/voice_lane",{"lane":"grok"})[0],401)
                self.assertEqual(call("/api/voice_lane",{"lane":"bogus"},True)[0],400)
                status, result = call("/api/voice_lane",{"lane":"grok"},True)
                self.assertEqual(status,200); self.assertEqual(result["lane"], "grok")
                self.assertEqual(os.environ["BARS_REALTIME_PROVIDER"], "grok")
                self.assertEqual(set(result), {"lane","label","note","ready","lanes"})
                code, gate = call("/tts",{"text":"hello"},True)
                self.assertEqual(code,409); self.assertEqual(gate["need_confirmation"]["bind_payload"],{"text":"hello","lane":"grok"})
                with patch.object(bars,"mint_grok_realtime") as mint:
                    self.assertEqual(call("/api/realtime_session",["grok"],True)[0],400)
                    code, gate = call("/api/realtime_session",{"provider":"grok"},True)
                    self.assertEqual(code,409); self.assertEqual(gate["need_confirmation"]["bind_payload"], {"provider":"grok"})
                    mint.assert_not_called()
            finally:
                httpd.shutdown(); httpd.server_close(); th.join()

if __name__ == "__main__":
    unittest.main()
