"""HTTP(S) client for sm-agent on each node (node token auth).

Agents serve HTTPS with a self-signed certificate. TLS verification follows SM_AGENT_CA_FILE (CA bundle / the
agents' certificates) or SM_AGENT_TLS_VERIFY (system CAs); plain-http fallback only with SM_AGENT_HTTP_FALLBACK.
"""
from __future__ import annotations

import time
from typing import Any, Optional, Union

import httpx

from . import db
from .config import settings
from .security import decrypt


class AgentError(RuntimeError):
    def __init__(self, msg: str, status: Optional[int] = None):
        super().__init__(msg)
        self.status = status

    @property
    def transient(self) -> bool:
        """Unreachable / TLS / 5xx: worth retrying (e.g. while the agent is being replaced)."""
        return self.status is None or self.status >= 500


def _verify() -> Union[bool, str]:
    if settings.sm_agent_ca_file:
        return settings.sm_agent_ca_file
    return settings.sm_agent_tls_verify


def _schemes() -> tuple[str, ...]:
    return ("https", "http") if settings.sm_agent_http_fallback else ("https",)


def base_url(node: dict) -> str:
    scheme = node.get("scheme") or "https"
    return f"{scheme}://{node['ip']}:{node['port']}"


def node(node_id: int) -> dict:
    n = db.one("SELECT * FROM nodes WHERE id=?", node_id)
    if not n:
        raise AgentError(f"node {node_id} not found", 404)
    return n


def _detail(r: httpx.Response) -> str:
    try:
        d = r.json().get("detail")
        return d if isinstance(d, str) else str(d)
    except Exception:
        return r.text[:500]


def _tls_error(exc: Exception) -> bool:
    return "SSL" in str(exc).upper() or "CERTIFICATE" in str(exc).upper()


def call(n: dict, method: str, path: str, json: Any = None, timeout: float = 60, token: Optional[str] = None,
         raw: bool = False) -> Any:
    tok = token if token is not None else decrypt(n["token_enc"])
    last = ""
    for scheme in _schemes():
        url = f"{scheme}://{n['ip']}:{n['port']}{path}"
        try:
            r = httpx.request(method, url, json=json, timeout=timeout, verify=_verify(),
                              headers={"Authorization": f"Bearer {tok}"})
        except httpx.ConnectError as exc:
            last = _unreachable(n, exc)
            continue
        except httpx.HTTPError as exc:
            if scheme == "https" and _tls_error(exc):
                last = f"{n['ip']}:{n['port']} TLS error ({exc})"
                continue
            raise AgentError(f"{n['ip']}: {exc}")
        if r.status_code >= 400:
            raise AgentError(f"{n['name']} ({n['ip']}): {_detail(r)} [HTTP {r.status_code}]", r.status_code)
        if raw:
            return r
        ct = r.headers.get("content-type", "")
        if "json" not in ct:
            return r.text
        try:
            return r.json()
        except ValueError:
            raise AgentError(f"{n['name']} ({n['ip']}): invalid JSON reply for {path}", 502)
    raise AgentError(last or _unreachable(n))


_LOOPBACK = {"127.0.0.1", "::1", "localhost"}
_lb_cache: dict[tuple[int, str], tuple[float, bool]] = {}


def _why(exc: Exception | None) -> str:
    if exc is None:
        return "Software Manager could not open a connection"
    text = str(exc).lower()
    if any(s in text for s in ("113", "network is unreachable", "host is unreachable", "no route to host")):
        return "that address is not reachable from Software Manager"
    if "refused" in text or "10061" in text:
        return "nothing is accepting connections there"
    if "timed out" in text or "timeout" in text or "10060" in text:
        return "the connection timed out"
    return "Software Manager could not open a connection"


def same_agent_on_loopback(n: dict, timeout: float = 2) -> bool:
    """True when this node's token is accepted by sm-agent on 127.0.0.1.

    A LAN address can be unreachable from the manager container (Docker host networking) while
    the same agent answers on loopback. /api/info checks the token so a different node is not blamed.
    """
    ip = (n.get("ip") or "").strip()
    if ip in _LOOPBACK:
        return False
    try:
        port = int(n.get("port") or 0)
        tok = decrypt(n["token_enc"])
    except Exception:
        return False
    if port <= 0 or port > 65535 or not tok:
        return False
    key = (port, tok)
    now = time.time()
    hit = _lb_cache.get(key)
    if hit and now - hit[0] < 20:
        return hit[1]
    ok = False
    for scheme in _schemes():
        try:
            r = httpx.get(
                f"{scheme}://127.0.0.1:{port}/api/info",
                timeout=timeout,
                verify=False,
                headers={"Authorization": f"Bearer {tok}"},
            )
            if r.status_code == 200:
                ok = True
                break
        except httpx.HTTPError:
            continue
    _lb_cache[key] = (now, ok)
    return ok


def _unreachable(n: dict, exc: Exception | None = None) -> str:
    """Plain-language reason a node call failed, plus a same-PC loopback hint when we can prove it."""
    ip = (n.get("ip") or "").strip()
    port = n.get("port")
    why = _why(exc)
    if ip in _LOOPBACK:
        return f"Cannot reach the agent at {ip}:{port} ({why}). Check that sm-agent is running."
    if same_agent_on_loopback(n):
        return (
            f"Cannot reach the agent at {ip}:{port} ({why}). "
            f"This agent's token is accepted on 127.0.0.1:{port}. "
            f"Open Nodes, choose Edit connection, set the IP to 127.0.0.1, and Save. "
            f"Do not add a second node for this PC."
        )
    return (
        f"Cannot reach the agent at {ip}:{port} ({why}). "
        f"If Software Manager and the agent are on the same PC, choose Edit connection and set the IP to 127.0.0.1."
    )


def stream(n: dict, path: str, dest, timeout: float = 3600) -> int:
    """Stream a GET response (e.g. pg_dump) into an open binary file; returns bytes written."""
    tok = decrypt(n["token_enc"])
    last = ""
    for scheme in _schemes():
        url = f"{scheme}://{n['ip']}:{n['port']}{path}"
        total = 0
        try:
            with httpx.stream("GET", url, timeout=httpx.Timeout(30, read=timeout), verify=_verify(),
                              headers={"Authorization": f"Bearer {tok}"}) as r:
                if r.status_code >= 400:
                    r.read()
                    raise AgentError(f"{n['name']}: {_detail(r)} [HTTP {r.status_code}]", r.status_code)
                for chunk in r.iter_bytes(1 << 20):
                    dest.write(chunk)
                    total += len(chunk)
            return total
        except httpx.ConnectError as exc:
            last = _unreachable(n, exc)
            continue
        except httpx.HTTPError as exc:
            if scheme == "https" and total == 0 and _tls_error(exc):
                last = f"{n['ip']}:{n['port']} TLS error ({exc})"
                continue
            raise AgentError(f"{n['name']}: {exc}")
    raise AgentError(last or _unreachable(n))


def health(n: dict, timeout: float = 5) -> bool:
    for scheme in _schemes():
        try:
            r = httpx.get(f"{scheme}://{n['ip']}:{n['port']}/health", timeout=timeout, verify=_verify())
            if r.status_code == 200:
                return True
        except httpx.HTTPError:
            continue
    return False
