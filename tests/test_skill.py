#!/usr/bin/env python3
"""Standalone unit tests for gizwits-openapi Skill CLI, QR renderer, and references."""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import secrets
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SKILL_DIR = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = SKILL_DIR / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import giz_cli  # noqa: E402
import qr_render  # noqa: E402


class GizwitsSkillTests(unittest.TestCase):
    def test_qr_encoder_renders_terminal_and_valid_png(self) -> None:
        key = secrets.token_bytes(32)
        uri = giz_cli.build_qr_uri(
            "s3j0nm4g8904rgudl1j5l.apigateway-cn-beijing.volceapi.com",
            "sid_0123456789abcdef1234",
            "cc_0123456789abcdef1234",
            key,
            1796300000,
        )
        mat_l = qr_render.encode_qr(uri, ec_level="L")
        mat_m = qr_render.encode_qr(uri, ec_level="M")
        self.assertGreaterEqual(len(mat_l), 45)
        self.assertGreaterEqual(len(mat_m), 45)
        term = qr_render.render_terminal_qr(mat_l, border=2, invert=True)
        self.assertTrue(len(term.splitlines()) >= 25)
        with tempfile.TemporaryDirectory() as tmp:
            plain_png = os.path.join(tmp, "qr_plain.png")
            code_png = os.path.join(tmp, "qr_with_code.png")
            w1, h1 = qr_render.write_qr_png(mat_l, plain_png, scale=6, border=4)
            w2, h2 = qr_render.write_qr_png(mat_l, code_png, scale=6, border=4, pair_code="4829")
            self.assertEqual(w1, h1)
            self.assertEqual(w2, w1)
            self.assertGreater(h2, h1 + 50)
            self.assertTrue(Path(plain_png).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
            self.assertTrue(Path(code_png).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))

    def test_qr_mode_auto_resolution_for_tty_and_non_tty(self) -> None:
        self.assertEqual(giz_cli.resolve_qr_mode("auto", is_tty=True), ("terminal", True, False))
        self.assertEqual(giz_cli.resolve_qr_mode("auto", png_out="/tmp/a.png", is_tty=True), ("both", True, True))
        self.assertEqual(giz_cli.resolve_qr_mode("auto", is_tty=False), ("image", False, True))
        self.assertEqual(giz_cli.resolve_qr_mode("terminal", is_tty=False), ("terminal", True, False))
        self.assertEqual(giz_cli.resolve_qr_mode("image", is_tty=True), ("image", False, True))
        self.assertEqual(giz_cli.resolve_qr_mode("both", is_tty=False), ("both", True, True))

    def test_login_start_only_and_wait_flow_hides_secrets_and_cleans_up(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cred_file = Path(tmp) / "credentials.json"
            png_file = Path(tmp) / "login.png"
            sid = "sid_0123456789abcdef1234"
            poll_secret = "poll_secret_do_not_expose_999"
            confirm_code = "cc_0123456789abcdef1234"
            pair_code = "5931"
            secret_token = "tok_end_to_end_secret_777"
            expires_at = 2_000_000_000

            with mock.patch.dict(os.environ, {"GIZWITS_CREDENTIALS_PATH": str(cred_file)}):
                def fake_start_http(method, url, headers=None, body=None, timeout=15.0):
                    if url.endswith("/healthz"):
                        return 200, {"ok": True, "pow_difficulty": 0}
                    if url.endswith("/v1/sessions"):
                        return 201, {
                            "sid": sid,
                            "poll_secret": poll_secret,
                            "confirm_code": confirm_code,
                            "pair_code": pair_code,
                            "expires_at": expires_at,
                            "poll_interval": 1,
                        }
                    raise AssertionError(f"Unexpected call: {method} {url}")

                with mock.patch.object(giz_cli, "_http_json", side_effect=fake_start_http):
                    buf = io.StringIO()
                    with contextlib.redirect_stdout(buf):
                        rc = giz_cli.main(["login", "--start-only", "--qr-mode", "image", "--png-out", str(png_file)])
                self.assertEqual(rc, 0)
                start_raw = buf.getvalue()
                self.assertNotIn(poll_secret, start_raw)
                start_out = json.loads(start_raw)
                self.assertEqual(start_out["status"], "pending")
                self.assertEqual(start_out["pair_code"], pair_code)
                self.assertEqual(start_out["qr_image"], str(png_file))
                self.assertNotIn("qr_terminal", start_out)
                self.assertTrue(png_file.is_file())

                pending_file = giz_cli.pending_login_path()
                self.assertEqual(stat.S_IMODE(pending_file.stat().st_mode), 0o600)
                pending = giz_cli.load_pending_login()
                assert pending is not None
                aes_key = giz_cli.b64u_decode(pending["aes_key_b64u"])
                encrypted = giz_cli.aes_gcm_encrypt(
                    json.dumps(
                        {
                            "v": 1,
                            "uid": "uid_demo_123456",
                            "token": secret_token,
                            "app_id": "42a7563f305342ae805cbb21d968a0ce",
                            "server": "api.gizwits.com",
                            "anonymous": False,
                            "product_keys": [],
                            "issued_at": 1764750000,
                        }
                    ).encode("utf-8"),
                    aes_key,
                    sid,
                    pair_code,
                )

                with mock.patch.object(
                    giz_cli,
                    "_http_json",
                    return_value=(200, {"status": "confirmed", "payload": encrypted}),
                ):
                    buf2 = io.StringIO()
                    with contextlib.redirect_stdout(buf2):
                        rc2 = giz_cli.main(["login", "--wait", "--timeout", "10"])
                self.assertEqual(rc2, 0)
                wait_raw = buf2.getvalue()
                self.assertNotIn(secret_token, wait_raw)
                self.assertTrue(json.loads(wait_raw)["logged_in"])
                self.assertFalse(pending_file.exists())
                self.assertFalse(png_file.exists())
                self.assertTrue(cred_file.is_file())

    def test_pow_solver_satisfies_leading_zero_bits(self) -> None:
        pow_ts, pow_nonce = giz_cli.solve_pow(12)
        digest = hashlib.sha256(f"gizwits-ai-relay:v1:{pow_ts}:{pow_nonce}".encode("utf-8")).digest()
        self.assertTrue(giz_cli._verify_leading_zero_bits(digest, 12))

    def test_aes_gcm_roundtrip_and_aad_protection(self) -> None:
        key = secrets.token_bytes(32)
        sid = "sid_0123456789abcdef"
        pair_code = "4829"
        plaintext = json.dumps({"uid": "u1", "token": "secret-tok", "app_id": "a" * 32, "server": "api.gizwits.com"}).encode("utf-8")
        enc = giz_cli.aes_gcm_encrypt(plaintext, key, sid, pair_code)
        self.assertEqual(enc["alg"], "aes-256-gcm")
        self.assertNotIn("secret-tok", json.dumps(enc))
        dec = giz_cli.aes_gcm_decrypt(enc, key, sid, pair_code)
        self.assertEqual(dec, plaintext)
        with self.assertRaises(Exception):
            giz_cli.aes_gcm_decrypt(enc, key, sid, "0000")

    def test_credentials_saved_0600_and_never_echoed_in_status(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cred_file = Path(tmp) / "creds" / "credentials.json"
            secret_token = "super_secret_token_abcdef1234567890"
            with mock.patch.dict(os.environ, {"GIZWITS_CREDENTIALS_PATH": str(cred_file)}):
                giz_cli.save_credentials(
                    {
                        "v": 1,
                        "uid": "uid_1234567890abcdef",
                        "token": secret_token,
                        "app_id": "42a7563f305342ae805cbb21d968a0ce",
                        "server": "api.gizwits.com",
                        "anonymous": False,
                        "product_keys": [],
                        "issued_at": 1764750000,
                    }
                )
                mode = stat.S_IMODE(cred_file.stat().st_mode)
                self.assertEqual(mode, 0o600)

                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    rc = giz_cli.main(["status"])
                self.assertEqual(rc, 0)
                output = buf.getvalue()
                self.assertNotIn(secret_token, output)
                parsed = json.loads(output)
                self.assertTrue(parsed["logged_in"])
                self.assertEqual(parsed["server"], "api.gizwits.com")

    def test_official_openapi_commands_headers_and_summary(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cred_file = Path(tmp) / "credentials.json"
            secret_token = "tok_live_secret_value_999"
            with mock.patch.dict(os.environ, {"GIZWITS_CREDENTIALS_PATH": str(cred_file)}):
                giz_cli.save_credentials(
                    {
                        "v": 1,
                        "uid": "uid_123456",
                        "token": secret_token,
                        "app_id": "42a7563f305342ae805cbb21d968a0ce",
                        "server": "api.gizwits.com",
                    }
                )

                # 1. datapoints --summary hits GET /app/datapoint?product_key=... without user token
                dp_payload = {
                    "name": "Demo Lamp",
                    "product_key": "pk123",
                    "protocolType": "standard",
                    "entities": [
                        {
                            "attrs": [
                                {"name": "LED_OnOff", "display_name": "开关", "type": "status_writable", "data_type": "bool"},
                                {"name": "Brightness", "display_name": "亮度", "type": "status_writable", "data_type": "uint8", "uint_spec": {"min": 0, "max": 100, "ratio": 1, "addition": 0}},
                            ]
                        }
                    ],
                }
                captured = {}

                def fake_http(method, url, headers=None, body=None, timeout=20.0):
                    captured.update(method=method, url=url, headers=headers or {}, body=body)
                    return 200, dp_payload

                with mock.patch.object(giz_cli, "_http_json", side_effect=fake_http):
                    buf = io.StringIO()
                    with contextlib.redirect_stdout(buf):
                        rc = giz_cli.main(["datapoints", "pk123", "--summary"])
                self.assertEqual(rc, 0)
                self.assertEqual(captured["method"], "GET")
                self.assertIn("/app/datapoint?product_key=pk123", captured["url"])
                self.assertNotIn("X-Gizwits-User-token", captured["headers"])
                res = json.loads(buf.getvalue())
                self.assertEqual(res["data"]["datapoint_count"], 2)
                self.assertEqual(res["data"]["datapoints"][0]["name"], "LED_OnOff")

                # 2. device-logs hits GET /app/devices/{did}/raw_data
                with mock.patch.object(giz_cli, "_http_json", side_effect=lambda m, u, **kw: (200, {"meta": {"type": "online"}, "objects": []})):
                    buf = io.StringIO()
                    with contextlib.redirect_stdout(buf):
                        rc = giz_cli.main(["device-logs", "did1", "--type", "online", "--start-time", "100", "--end-time", "200"])
                self.assertEqual(rc, 0)

                # 3. group-control & scene-run dry-run preview
                for argv, expect_path in (
                    (["group-control", "grp1", "--attrs", '{"power": false}', "--dry-run"], "/app/group/grp1/control"),
                    (["scene-run", "scn1", "--dry-run"], "/app/scene/scn1/task"),
                ):
                    buf = io.StringIO()
                    with contextlib.redirect_stdout(buf):
                        rc = giz_cli.main(argv)
                    self.assertEqual(rc, 0)
                    out = buf.getvalue()
                    self.assertNotIn(secret_token, out)
                    self.assertIn(expect_path, out)

                # 4. agg-data uses PUT /app/devdata/{did}/agg_data
                with mock.patch.object(giz_cli, "_http_json", side_effect=fake_http):
                    buf = io.StringIO()
                    with contextlib.redirect_stdout(buf):
                        rc = giz_cli.main(["agg-data", "did1", "--start-ts", "1000", "--end-ts", "2000", "--attrs", "temp", "--aggregator", "avg", "--unit", "hours"])
                self.assertEqual(rc, 0)
                self.assertEqual(captured["method"], "PUT")
                self.assertIn("/app/devdata/did1/agg_data?", captured["url"])

                # 5. Path traversal / SSRF blocked
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    rc = giz_cli.main(["call", "GET", "https://evil.example/steal"])
                self.assertEqual(rc, 1)
                self.assertEqual(json.loads(buf.getvalue())["error"], "INVALID_PATH")

                # 6. 9006 triggers AUTH_EXPIRED (exit 2) & redacts token; 9020 does NOT falsely trigger AUTH_EXPIRED
                for err_code, expected_rc, expected_err in ((9006, 2, "AUTH_EXPIRED"), (9020, 1, None)):
                    fake_resp = (400, {"error_code": err_code, "error_message": f"err {secret_token}"})
                    with mock.patch.object(giz_cli, "_http_json", return_value=fake_resp):
                        buf = io.StringIO()
                        with contextlib.redirect_stdout(buf):
                            rc = giz_cli.main(["devices"])
                    self.assertEqual(rc, expected_rc)
                    raw = buf.getvalue()
                    self.assertNotIn(secret_token, raw)
                    if expected_err:
                        self.assertEqual(json.loads(raw)["error"], expected_err)

    def test_all_reference_files_exist(self) -> None:
        refs = SKILL_DIR / "references"
        expected = [
            "index.md",
            "users_and_messages.md",
            "bindings_and_devices.md",
            "sharing.md",
            "groups_and_scenes.md",
            "rules.md",
            "schedulers.md",
            "system_and_errors.md",
        ]
        for fname in expected:
            path = refs / fname
            self.assertTrue(path.is_file(), f"Missing reference file: {fname}")
            self.assertGreater(path.stat().st_size, 500)


if __name__ == "__main__":
    unittest.main()
