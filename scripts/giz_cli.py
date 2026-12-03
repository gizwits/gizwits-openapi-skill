#!/usr/bin/env python3
"""Gizwits OpenAPI CLI for Agent Skills.

Credentials are obtained via E2E-encrypted QR scan from the Gizwits iOS DemoApp
and persisted locally with 0600 permissions. Plaintext tokens are NEVER printed
to stdout/stderr so they never enter LLM context or transcripts.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import platform
import secrets
import stat
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import qr_render  # noqa: E402

DEFAULT_RELAY_URL = "https://s3j0nm4g8904rgudl1j5l.apigateway-cn-beijing.volceapi.com"
ALLOWED_GIZWITS_SERVERS = frozenset({"api.gizwits.com", "usapi.gizwits.com", "euapi.gizwits.com"})
AUTH_EXPIRED_CODES = frozenset({9004, 9006, 9020})
DEFAULT_CREDENTIALS_PATH = Path.home() / ".config" / "gizwits-skill" / "credentials.json"


def b64u_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def b64u_decode(value: str) -> bytes:
    pad = "=" * ((4 - len(value) % 4) % 4)
    return base64.urlsafe_b64decode((value + pad).encode("ascii"))


def mask_identifier(value: str) -> str:
    if not value:
        return ""
    if len(value) <= 8:
        return value[:2] + "****"
    return f"{value[:4]}...{value[-4:]}"


def region_name(server: str) -> str:
    if server.startswith("us"):
        return "美国区域 (usapi.gizwits.com)"
    if server.startswith("eu"):
        return "欧洲区域 (euapi.gizwits.com)"
    return "中国区域 (api.gizwits.com)"


def credentials_path() -> Path:
    env_path = os.environ.get("GIZWITS_CREDENTIALS_PATH", "").strip()
    if env_path:
        return Path(env_path).expanduser()
    return DEFAULT_CREDENTIALS_PATH


def save_credentials(creds: Dict[str, Any], path: Optional[Path] = None) -> Path:
    target = path or credentials_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(target.parent, stat.S_IRWXU)
    except OSError:
        pass
    raw = (json.dumps(creds, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    fd, tmp_name = tempfile.mkstemp(prefix=".cred-", dir=str(target.parent))
    try:
        os.fchmod(fd, stat.S_IRUSR | stat.S_IWUSR)
        os.write(fd, raw)
        os.close(fd)
        fd = -1
        os.replace(tmp_name, target)
        os.chmod(target, stat.S_IRUSR | stat.S_IWUSR)
    finally:
        if fd >= 0:
            os.close(fd)
        if os.path.exists(tmp_name):
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
    return target


def load_credentials(path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    target = path or credentials_path()
    if not target.is_file():
        return None
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(data, dict):
        return None
    if not data.get("token") or not data.get("app_id") or data.get("server") not in ALLOWED_GIZWITS_SERVERS:
        return None
    return data


def safe_credential_summary(creds: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "logged_in": True,
        "server": creds["server"],
        "region": region_name(creds["server"]),
        "app_id": creds["app_id"],
        "uid_masked": mask_identifier(str(creds.get("uid", ""))),
        "anonymous": bool(creds.get("anonymous", False)),
        "display_name": creds.get("display_name"),
        "product_keys": creds.get("product_keys", []),
        "issued_at": creds.get("issued_at"),
        "authorized_at": creds.get("authorized_at"),
    }


def _verify_leading_zero_bits(digest: bytes, bits: int) -> bool:
    if bits <= 0:
        return True
    full_bytes, rem_bits = divmod(bits, 8)
    for i in range(full_bytes):
        if digest[i] != 0:
            return False
    if rem_bits:
        mask = (0xFF << (8 - rem_bits)) & 0xFF
        if digest[full_bytes] & mask:
            return False
    return True


def solve_pow(difficulty: int, ts: Optional[int] = None) -> Tuple[int, str]:
    pow_ts = int(time.time()) if ts is None else ts
    if difficulty <= 0:
        return pow_ts, "0"
    nonce = 0
    prefix = f"gizwits-ai-relay:v1:{pow_ts}:"
    while True:
        candidate = str(nonce)
        digest = hashlib.sha256((prefix + candidate).encode("utf-8")).digest()
        if _verify_leading_zero_bits(digest, difficulty):
            return pow_ts, candidate
        nonce += 1


def aes_gcm_encrypt(plaintext: bytes, key: bytes, sid: str, pair_code: str, nonce: Optional[bytes] = None) -> Dict[str, str]:
    if len(key) != 32:
        raise ValueError("AES-256 key must be 32 bytes")
    iv = nonce if nonce is not None else secrets.token_bytes(12)
    aad = f"{sid}:{pair_code}".encode("utf-8")
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM  # type: ignore

        ct_and_tag = AESGCM(key).encrypt(iv, plaintext, aad)
        ciphertext, tag = ct_and_tag[:-16], ct_and_tag[-16:]
    except ImportError:
        from Crypto.Cipher import AES  # type: ignore

        cipher = AES.new(key, AES.MODE_GCM, nonce=iv)
        cipher.update(aad)
        ciphertext, tag = cipher.encrypt_and_digest(plaintext)
    return {
        "alg": "aes-256-gcm",
        "nonce": b64u_encode(iv),
        "ciphertext": b64u_encode(ciphertext),
        "tag": b64u_encode(tag),
    }


def aes_gcm_decrypt(encrypted: Dict[str, Any], key: bytes, sid: str, pair_code: str) -> bytes:
    if encrypted.get("alg") != "aes-256-gcm":
        raise ValueError(f"Unsupported encryption algorithm: {encrypted.get('alg')}")
    if len(key) != 32:
        raise ValueError("AES-256 key must be 32 bytes")
    nonce = b64u_decode(str(encrypted["nonce"]))
    ciphertext = b64u_decode(str(encrypted["ciphertext"]))
    tag = b64u_decode(str(encrypted["tag"]))
    aad = f"{sid}:{pair_code}".encode("utf-8")
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM  # type: ignore

        return AESGCM(key).decrypt(nonce, ciphertext + tag, aad)
    except ImportError:
        from Crypto.Cipher import AES  # type: ignore

        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        cipher.update(aad)
        return cipher.decrypt_and_verify(ciphertext, tag)


def _http_json(
    method: str,
    url: str,
    headers: Optional[Dict[str, str]] = None,
    body: Optional[Dict[str, Any]] = None,
    timeout: float = 15.0,
) -> Tuple[int, Any]:
    req_headers = {"Accept": "application/json", "User-Agent": "gizwits-openapi-skill/1.0"}
    if headers:
        req_headers.update(headers)
    raw_body: Optional[bytes] = None
    if body is not None:
        raw_body = json.dumps(body, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        req_headers.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=raw_body, headers=req_headers, method=method.upper())
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = resp.status
            raw = resp.read()
    except urllib.error.HTTPError as err:
        status = err.code
        raw = err.read()
    if not raw:
        return status, {}
    try:
        return status, json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return status, {"raw": raw.decode("utf-8", errors="replace")[:500]}


def build_qr_uri(relay_host: str, sid: str, confirm_code: str, key: bytes, expires_at: int) -> str:
    params = urllib.parse.urlencode(
        [
            ("v", "1"),
            ("h", relay_host.lower()),
            ("sid", sid),
            ("cc", confirm_code),
            ("k", b64u_encode(key)),
            ("exp", str(expires_at)),
        ]
    )
    return f"gizwits-ai://auth?{params}"


def redact_secrets(obj: Any, secrets_list: List[str]) -> Any:
    active = [s for s in secrets_list if s]
    if not active:
        return obj
    if isinstance(obj, str):
        out = obj
        for sec in active:
            out = out.replace(sec, "[REDACTED]")
        return out
    if isinstance(obj, list):
        return [redact_secrets(item, active) for item in obj]
    if isinstance(obj, dict):
        return {k: redact_secrets(v, active) for k, v in obj.items()}
    return obj


def _print_json(data: Dict[str, Any]) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))


def cmd_login(args: argparse.Namespace) -> int:
    relay_url = (args.relay or os.environ.get("GIZWITS_RELAY_URL") or DEFAULT_RELAY_URL).rstrip("/")
    parsed = urllib.parse.urlparse(relay_url)
    if parsed.scheme != "https" and not args.allow_http:
        _print_json({"ok": False, "error": "INSECURE_RELAY", "message": "Relay URL must use https://"})
        return 1
    relay_host = parsed.hostname or ""
    if not relay_host:
        _print_json({"ok": False, "error": "INVALID_RELAY", "message": "Invalid relay URL"})
        return 1

    # 1. Read PoW difficulty from /healthz (fallback 16)
    pow_difficulty = 16
    try:
        h_status, h_body = _http_json("GET", f"{relay_url}/healthz", timeout=10)
        if h_status == 200 and isinstance(h_body, dict) and isinstance(h_body.get("pow_difficulty"), int):
            pow_difficulty = h_body["pow_difficulty"]
    except Exception:
        pass

    pow_ts, pow_nonce = solve_pow(pow_difficulty)
    create_headers: Dict[str, str] = {}
    relay_key = args.relay_key or os.environ.get("GIZWITS_RELAY_KEY", "").strip()
    if relay_key:
        create_headers["X-Relay-Key"] = relay_key

    client_name = args.client_name or os.environ.get("GIZWITS_CLIENT_NAME", "AI Skill CLI")
    client_platform = f"{platform.system()} {platform.machine()}".strip()

    status, created = _http_json(
        "POST",
        f"{relay_url}/v1/sessions",
        headers=create_headers,
        body={
            "client_name": client_name,
            "client_platform": client_platform,
            "pow_ts": pow_ts,
            "pow_nonce": pow_nonce,
        },
        timeout=15,
    )
    if status != 201 or not isinstance(created, dict) or "sid" not in created:
        _print_json({"ok": False, "error": "CREATE_SESSION_FAILED", "status": status, "detail": created})
        return 1

    sid = str(created["sid"])
    poll_secret = str(created["poll_secret"])
    confirm_code = str(created["confirm_code"])
    pair_code = str(created["pair_code"])
    expires_at = int(created["expires_at"])
    poll_interval = max(1, int(created.get("poll_interval", 2)))

    # 2. Generate local-only 32B AES-256 key and render QR code
    aes_key = secrets.token_bytes(32)
    qr_uri = build_qr_uri(relay_host, sid, confirm_code, aes_key, expires_at)
    matrix = qr_render.encode_qr(qr_uri, ec_level="L")

    png_path = args.png_out or "/tmp/gizwits-ai-login-qr.png"
    try:
        qr_render.write_qr_png(matrix, png_path, scale=8, border=4)
    except OSError:
        png_path = ""

    # Display QR + 4-digit pairing code on stderr so humans see it immediately even if stdout is captured.
    out = sys.stderr
    if not args.no_qr_ascii:
        print("\n" + qr_render.render_terminal_qr(matrix, border=2, invert=True), file=out)
    print("\n============================================", file=out)
    print("请打开 Gizwits iOS DemoApp → 设备页右上角「扫一扫」扫描上方二维码", file=out)
    print(f"4 位配对确认码：  {pair_code}", file=out)
    if png_path:
        print(f"二维码图片已保存： {png_path}", file=out)
    print(f"有效期：{max(1, expires_at - int(time.time()))} 秒（正在等待手机端确认…）", file=out)
    print("============================================\n", file=out, flush=True)

    # 3. Poll until confirmed, expired, or cancelled
    deadline = min(expires_at, int(time.time()) + int(args.timeout)) if args.timeout else expires_at
    poll_headers = {"Authorization": f"Bearer {poll_secret}"}
    try:
        while time.time() < deadline:
            p_status, polled = _http_json("GET", f"{relay_url}/v1/sessions/{sid}/poll", headers=poll_headers, timeout=15)
            if p_status == 200 and isinstance(polled, dict):
                if polled.get("status") == "confirmed" and isinstance(polled.get("payload"), dict):
                    plaintext = aes_gcm_decrypt(polled["payload"], aes_key, sid, pair_code)
                    creds = json.loads(plaintext.decode("utf-8"))
                    if not isinstance(creds, dict) or not creds.get("token") or not creds.get("uid") or not creds.get("app_id"):
                        _print_json({"ok": False, "error": "INVALID_DECRYPTED_CREDENTIALS"})
                        return 1
                    if creds.get("server") not in ALLOWED_GIZWITS_SERVERS:
                        _print_json({"ok": False, "error": "INVALID_SERVER_REGION"})
                        return 1
                    creds["authorized_at"] = int(time.time())
                    saved_path = save_credentials(creds)
                    summary = safe_credential_summary(creds)
                    summary["ok"] = True
                    summary["credentials_file"] = str(saved_path)
                    _print_json(summary)
                    return 0
                time.sleep(poll_interval)
                continue
            if p_status == 404:
                _print_json({"ok": False, "error": "SESSION_EXPIRED", "message": "扫码会话已过期或被取消，请重新执行 login。"})
                return 1
            if p_status == 429:
                time.sleep(poll_interval * 2)
                continue
            _print_json({"ok": False, "error": "POLL_FAILED", "status": p_status, "detail": polled})
            return 1
    except KeyboardInterrupt:
        try:
            _http_json("DELETE", f"{relay_url}/v1/sessions/{sid}", headers=poll_headers, timeout=5)
        except Exception:
            pass
        _print_json({"ok": False, "error": "CANCELLED", "message": "用户已取消扫码登录。"})
        return 130

    try:
        _http_json("DELETE", f"{relay_url}/v1/sessions/{sid}", headers=poll_headers, timeout=5)
    except Exception:
        pass
    _print_json({"ok": False, "error": "TIMEOUT", "message": "等待扫码超时，请重新执行 login。"})
    return 1


def cmd_status(_args: argparse.Namespace) -> int:
    creds = load_credentials()
    if not creds:
        _print_json(
            {
                "ok": True,
                "logged_in": False,
                "credentials_file": str(credentials_path()),
                "hint": "Run `python3 scripts/giz_cli.py login` and scan QR code with DemoApp.",
            }
        )
        return 0
    summary = safe_credential_summary(creds)
    summary["ok"] = True
    summary["credentials_file"] = str(credentials_path())
    _print_json(summary)
    return 0


def cmd_logout(_args: argparse.Namespace) -> int:
    target = credentials_path()
    removed = False
    if target.exists():
        target.unlink()
        removed = True
    _print_json({"ok": True, "logged_in": False, "removed": removed})
    return 0


def _call_gizwits_openapi(
    method: str,
    path: str,
    query: Optional[List[Tuple[str, str]]] = None,
    body: Optional[Dict[str, Any]] = None,
    extra_headers: Optional[Dict[str, str]] = None,
    dry_run: bool = False,
) -> int:
    creds = load_credentials()
    if not creds:
        _print_json(
            {
                "ok": False,
                "error": "NOT_LOGGED_IN",
                "action": "run `python3 scripts/giz_cli.py login` and scan QR code with DemoApp",
            }
        )
        return 2

    if not path.startswith("/") or "://" in path or ".." in path.split("/"):
        _print_json({"ok": False, "error": "INVALID_PATH", "message": "OpenAPI path must start with '/' (e.g. /app/bindings)"})
        return 1

    server = str(creds["server"])
    url = f"https://{server}{path}"
    if query:
        sep = "&" if "?" in url else "?"
        url = f"{url}{sep}{urllib.parse.urlencode(query)}"

    if dry_run:
        _print_json(
            {
                "ok": True,
                "dry_run": True,
                "method": method.upper(),
                "url": url,
                "server": server,
                "app_id": creds["app_id"],
                "body": body,
            }
        )
        return 0

    headers = {
        "X-Gizwits-Application-Id": str(creds["app_id"]),
        "X-Gizwits-User-token": str(creds["token"]),
    }
    if extra_headers:
        for k, v in extra_headers.items():
            # Prevent callers from overriding auth headers to leak token elsewhere
            if k.lower() not in ("x-gizwits-user-token", "host"):
                headers[k] = v

    status, resp = _http_json(method, url, headers=headers, body=body, timeout=20.0)
    safe_resp = redact_secrets(resp, [str(creds["token"])])

    err_code = None
    if isinstance(safe_resp, dict) and safe_resp.get("error_code") is not None:
        try:
            err_code = int(safe_resp["error_code"])
        except (TypeError, ValueError):
            err_code = None

    if status == 401 or (err_code in AUTH_EXPIRED_CODES):
        _print_json(
            {
                "ok": False,
                "error": "AUTH_EXPIRED",
                "status": status,
                "error_code": err_code,
                "detail": safe_resp,
                "action": "run `python3 scripts/giz_cli.py login` to re-authorize via DemoApp QR scan",
            }
        )
        return 2

    ok = (200 <= status < 300) and (err_code in (None, 0))
    _print_json({"ok": ok, "status": status, "server": server, "data": safe_resp})
    return 0 if ok else 1


def cmd_user(_args: argparse.Namespace) -> int:
    return _call_gizwits_openapi("GET", "/app/users")


def cmd_devices(args: argparse.Namespace) -> int:
    query: List[Tuple[str, str]] = [("limit", str(args.limit)), ("skip", str(args.skip))]
    if args.show_disabled:
        query.append(("show_disabled", "1"))
    return _call_gizwits_openapi("GET", "/app/bindings", query=query)


def cmd_device_status(args: argparse.Namespace) -> int:
    did = urllib.parse.quote(args.did.strip(), safe="")
    return _call_gizwits_openapi("GET", f"/app/devdata/{did}/latest")


def cmd_control(args: argparse.Namespace) -> int:
    did = urllib.parse.quote(args.did.strip(), safe="")
    if args.attrs and args.raw:
        _print_json({"ok": False, "error": "INVALID_ARGS", "message": "Specify either --attrs or --raw, not both"})
        return 1
    if not args.attrs and not args.raw:
        _print_json({"ok": False, "error": "INVALID_ARGS", "message": "Provide --attrs '{\"key\": value}' or --raw '[...]'"} )
        return 1
    try:
        if args.attrs:
            attrs = json.loads(args.attrs)
            if not isinstance(attrs, dict) or not attrs:
                raise ValueError("--attrs must be a non-empty JSON object")
            body: Dict[str, Any] = {"attrs": attrs}
        else:
            raw_bytes = json.loads(args.raw)
            if not isinstance(raw_bytes, list) or not raw_bytes:
                raise ValueError("--raw must be a non-empty JSON array of byte integers")
            body = {"raw": raw_bytes}
    except (json.JSONDecodeError, ValueError) as exc:
        _print_json({"ok": False, "error": "INVALID_JSON", "message": str(exc)})
        return 1
    return _call_gizwits_openapi("POST", f"/app/control/{did}", body=body, dry_run=args.dry_run)


def cmd_call(args: argparse.Namespace) -> int:
    query: List[Tuple[str, str]] = []
    for item in args.query or []:
        if "=" not in item:
            _print_json({"ok": False, "error": "INVALID_QUERY", "message": f"Expected key=value, got: {item}"})
            return 1
        k, v = item.split("=", 1)
        query.append((k, v))

    extra_headers: Dict[str, str] = {}
    for item in args.header or []:
        if ":" not in item:
            _print_json({"ok": False, "error": "INVALID_HEADER", "message": f"Expected Key:Value, got: {item}"})
            return 1
        k, v = item.split(":", 1)
        extra_headers[k.strip()] = v.strip()

    body: Optional[Dict[str, Any]] = None
    if args.json:
        try:
            parsed = json.loads(args.json)
            if not isinstance(parsed, dict):
                raise ValueError("--json root must be an object")
            body = parsed
        except (json.JSONDecodeError, ValueError) as exc:
            _print_json({"ok": False, "error": "INVALID_JSON", "message": str(exc)})
            return 1

    return _call_gizwits_openapi(
        args.method.upper(),
        args.path,
        query=query or None,
        body=body,
        extra_headers=extra_headers or None,
        dry_run=args.dry_run,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="giz_cli.py", description="Gizwits OpenAPI CLI for Agent Skills")
    sub = parser.add_subparsers(dest="command", required=True)

    p_login = sub.add_parser("login", help="Generate QR code and wait for Gizwits DemoApp confirmation")
    p_login.add_argument("--relay", help=f"Relay base URL (default: {DEFAULT_RELAY_URL})")
    p_login.add_argument("--client-name", help="Display name shown on DemoApp confirmation screen")
    p_login.add_argument("--relay-key", help="Optional X-Relay-Key if enabled on veFaaS")
    p_login.add_argument("--png-out", help="Path to write QR PNG (default: /tmp/gizwits-ai-login-qr.png)")
    p_login.add_argument("--timeout", type=int, default=180, help="Max wait seconds (default: 180)")
    p_login.add_argument("--no-qr-ascii", action="store_true", help="Skip printing ASCII QR to terminal")
    p_login.add_argument("--allow-http", action="store_true", help="Allow http:// relay URL (local tests only)")
    p_login.set_defaults(func=cmd_login)

    p_status = sub.add_parser("status", help="Show current login status without revealing token")
    p_status.set_defaults(func=cmd_status)

    p_logout = sub.add_parser("logout", help="Delete local credentials")
    p_logout.set_defaults(func=cmd_logout)

    p_user = sub.add_parser("user", help="Fetch current user profile (GET /app/users)")
    p_user.set_defaults(func=cmd_user)

    p_dev = sub.add_parser("devices", help="List bound devices (GET /app/bindings)")
    p_dev.add_argument("--limit", type=int, default=20)
    p_dev.add_argument("--skip", type=int, default=0)
    p_dev.add_argument("--show-disabled", action="store_true")
    p_dev.set_defaults(func=cmd_devices)

    p_ds = sub.add_parser("device-status", help="Get device latest data points (GET /app/devdata/{did}/latest)")
    p_ds.add_argument("did", help="Device ID (did)")
    p_ds.set_defaults(func=cmd_device_status)

    p_ctl = sub.add_parser("control", help="Send device control command (POST /app/control/{did})")
    p_ctl.add_argument("did", help="Device ID (did)")
    p_ctl.add_argument("--attrs", help='Data point JSON object, e.g. \'{"power": true}\'')
    p_ctl.add_argument("--raw", help="Raw byte array JSON, e.g. '[16, 1, 2]'")
    p_ctl.add_argument("--dry-run", action="store_true", help="Preview request without sending")
    p_ctl.set_defaults(func=cmd_control)

    p_call = sub.add_parser("call", help="Call any Gizwits OpenAPI endpoint")
    p_call.add_argument("method", choices=["GET", "POST", "PUT", "DELETE", "PATCH", "get", "post", "put", "delete", "patch"])
    p_call.add_argument("path", help="OpenAPI path starting with '/', e.g. /app/bindings")
    p_call.add_argument("--query", action="append", help="Query parameter k=v (repeatable)")
    p_call.add_argument("--json", help="JSON object request body")
    p_call.add_argument("--header", action="append", help="Additional header Key:Value (repeatable)")
    p_call.add_argument("--dry-run", action="store_true", help="Preview request without sending")
    p_call.set_defaults(func=cmd_call)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
