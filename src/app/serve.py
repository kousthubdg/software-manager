"""Entry point: HTTPS by default (self-signed certificate generated once under the state dir), then uvicorn."""
from __future__ import annotations

import ipaddress
import logging
import shutil
import subprocess
from datetime import datetime, timedelta, timezone

import uvicorn

from .config import STATE, settings

log = logging.getLogger("software-manager.serve")


def _openssl_cert(crt, key) -> bool:
    openssl = shutil.which("openssl")
    if not openssl:
        return False
    try:
        ipaddress.ip_address(settings.sys_ip)
        own = f"IP:{settings.sys_ip}"
    except ValueError:
        own = f"DNS:{settings.sys_ip}"
    san = f"subjectAltName={own},IP:127.0.0.1,DNS:localhost"
    try:
        p = subprocess.run([openssl, "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-sha256", "-days", "3650",
                            "-subj", "/CN=software-manager", "-addext", san, "-keyout", str(key), "-out", str(crt)],
                           capture_output=True, text=True)
    except OSError as exc:
        log.warning("openssl certificate failed: %s", exc)
        return False
    if p.returncode != 0:
        crt.unlink(missing_ok=True)
        key.unlink(missing_ok=True)
        log.warning("openssl certificate failed: %s", p.stderr.strip()[-500:])
        return False
    try:
        key.chmod(0o600)
    except OSError:
        pass
    return True


def _cryptography_cert(crt, key) -> bool:
    """Same self-signed cert when the openssl CLI is not installed (typical on Windows)."""
    try:
        from cryptography import x509
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import rsa
        from cryptography.x509.oid import NameOID
    except ImportError as exc:
        log.warning("cryptography is not available for a self-signed certificate: %s", exc)
        return False
    names: list = []
    seen: set = set()

    def add(name) -> None:
        mark = (type(name).__name__, str(getattr(name, "value", name)))
        if mark not in seen:
            seen.add(mark)
            names.append(name)

    add(x509.DNSName("localhost"))
    add(x509.IPAddress(ipaddress.ip_address("127.0.0.1")))
    host = (settings.sys_ip or "").strip()
    if host:
        try:
            add(x509.IPAddress(ipaddress.ip_address(host)))
        except ValueError:
            add(x509.DNSName(host))
    now = datetime.now(timezone.utc)
    key_obj = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    cert = (
        x509.CertificateBuilder()
        .subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "software-manager")]))
        .issuer_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "software-manager")]))
        .public_key(key_obj.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(minutes=5))
        .not_valid_after(now + timedelta(days=3650))
        .add_extension(x509.SubjectAlternativeName(names), critical=False)
        .sign(key_obj, hashes.SHA256())
    )
    key_tmp, crt_tmp = key.with_suffix(".key.part"), crt.with_suffix(".crt.part")
    try:
        key_tmp.write_bytes(key_obj.private_bytes(
            serialization.Encoding.PEM, serialization.PrivateFormat.TraditionalOpenSSL, serialization.NoEncryption()))
        crt_tmp.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
        key_tmp.replace(key)
        crt_tmp.replace(crt)
    except OSError as exc:
        key_tmp.unlink(missing_ok=True)
        crt_tmp.unlink(missing_ok=True)
        crt.unlink(missing_ok=True)
        key.unlink(missing_ok=True)
        log.warning("could not write self-signed certificate: %s", exc)
        return False
    try:
        key.chmod(0o600)
    except OSError:
        pass
    return True


def ensure_cert() -> tuple[str, str]:
    if settings.sm_tls_cert and settings.sm_tls_key:
        return settings.sm_tls_cert, settings.sm_tls_key
    d = STATE / "tls"
    d.mkdir(parents=True, exist_ok=True)
    crt, key = d / "server.crt", d / "server.key"
    if not (crt.is_file() and key.is_file()):
        if not _openssl_cert(crt, key) and not _cryptography_cert(crt, key):
            raise SystemExit("self-signed certificate generation failed (openssl CLI missing or rejected, and the "
                             "cryptography fallback did not write a certificate)")
    return str(crt), str(key)


def main() -> None:
    kw: dict = {}
    if settings.sm_https:
        kw["ssl_certfile"], kw["ssl_keyfile"] = ensure_cert()
    uvicorn.run("app.main:app", host=settings.host, port=settings.service_port, log_level=settings.log_level.lower(),
                proxy_headers=False, **kw)


if __name__ == "__main__":
    main()
