#!/usr/bin/env python3
"""Unit and integration tests for gizwits-openapi Skill CLI and QR renderer."""

from __future__ import annotations

import contextlib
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
RELAY_DIR = SKILL_DIR.parent / "vefaas-qr-relay"
sys.path.insert(0, str(SCRIPTS_DIR))
sys.path.insert(0, str(RELAY_DIR))

import giz_cli  # noqa: E402
import qr_render  # noqa: E402
import server as relay_server  # noqa: E402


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
            png_path = os.path.join(tmp, "qr.png")
            qr_render.write_qr_png(mat_l, png_path, scale=6, border=4)
            data = Path(png_path).read_bytes()
            self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))

    def test_pow_solver_matches_vefaas_relay_verifier(self) -> None:
        pow_ts, pow_nonce = giz_cli.solve_pow(12)
        self.assertTrue(relay_server.verify_pow(pow_ts, pow_nonce, difficulty=12, window_seconds=120))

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

    def test_openapi_call_auth_expired_and_token_redaction(self) -> None:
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

                # Dry-run never hits network and never reveals token
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    rc = giz_cli.main(["control", "did123", "--attrs", '{"power": true}', "--dry-run"])
                self.assertEqual(rc, 0)
                self.assertNotIn(secret_token, buf.getvalue())
                self.assertIn("/app/control/did123", buf.getvalue())

                # Path traversal / SSRF blocked
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    rc = giz_cli.main(["call", "GET", "https://evil.example/steal"])
                self.assertEqual(rc, 1)
                self.assertEqual(json.loads(buf.getvalue())["error"], "INVALID_PATH")

                # 9004 triggers structured AUTH_EXPIRED (exit code 2) & redacts echoed token
                fake_resp = (400, {"error_code": 9004, "error_message": f"invalid token {secret_token}"})
                with mock.patch.object(giz_cli, "_http_json", return_value=fake_resp):
                    buf = io.StringIO()
                    with contextlib.redirect_stdout(buf):
                        rc = giz_cli.main(["devices"])
                self.assertEqual(rc, 2)
                raw = buf.getvalue()
                self.assertNotIn(secret_token, raw)
                parsed = json.loads(raw)
                self.assertEqual(parsed["error"], "AUTH_EXPIRED")
                self.assertEqual(parsed["error_code"], 9004)


if __name__ == "__main__":
    unittest.main()
