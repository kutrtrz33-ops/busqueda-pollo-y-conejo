#!/usr/bin/env python3
"""Revisa texto antes del commit y oculta los valores sensibles en sus avisos.

Por defecto inspecciona los blobs staged de Git (el contenido que entraría al commit).
Use --worktree para incluir además archivos rastreados y no ignorados del árbol actual.
"""
from __future__ import annotations

import argparse
import ipaddress
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLACEHOLDERS = {
    "change_me_not_a_secret",
    "change_me",
    "replace_me",
    "your_value_here",
    "your_secret_here",
    "store_in_password_manager",
    "not_documented_here",
    "disabled_if_available",
    "optional_if_available",
    "wpa3_personal_or_wpa2_aes",
    "<redacted>",
    "<placeholder>",
    "${placeholder}",
}
CREDENTIAL_ASSIGNMENT = re.compile(
    r"(?i)(?<![A-Za-z0-9])(?:[A-Za-z0-9]+[_-])*"
    r"(?:password|passwd|passphrase|secret|token|api[_-]?key|ssid|bssid|"
    r"mac(?:address)?|serial(?:number)?|sn|username)\b"
    r"\s*[\"']?\s*[:=]\s*[\"']?([^\s\"'`,;}\]]+)"
)
IPV4 = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")
IPV6 = re.compile(r"(?<![0-9A-Fa-f:])(?:[0-9A-Fa-f]{0,4}:){2,7}[0-9A-Fa-f]{0,4}(?![0-9A-Fa-f:])")
HARDWARE_ID_PATTERN = re.compile(r"(?i)(?<![0-9a-f])(?:[0-9a-f]{2}[:-]){5}[0-9a-f]{2}(?![0-9a-f])")
DOC_IPV4 = tuple(
    ipaddress.ip_network(net)
    for net in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24")
)
DOC_IPV6 = ipaddress.ip_network("2001:db8::/32")


def git_bytes(*args: str) -> bytes:
    result = subprocess.run(
        ["git", *args], cwd=ROOT, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, check=False,
    )
    if result.returncode:
        message = result.stderr.decode("utf-8", "replace").strip()
        raise RuntimeError(message or "No se pudo consultar Git.")
    return result.stdout


def candidate_files(worktree: bool) -> list[tuple[str, bytes]]:
    if worktree:
        raw = git_bytes("ls-files", "--cached", "--others", "--exclude-standard", "-z")
        paths = [p.decode("utf-8", "surrogateescape") for p in raw.split(b"\0") if p]
        found: list[tuple[str, bytes]] = []
        for name in paths:
            path = ROOT / name
            if path.is_file():
                found.append((name, path.read_bytes()))
        return found

    raw = git_bytes("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z")
    paths = [p.decode("utf-8", "surrogateescape") for p in raw.split(b"\0") if p]
    found = []
    for name in paths:
        blob = git_bytes("show", f":{name}")
        found.append((name, blob))
    return found


def is_sensitive_ip(text: str) -> bool:
    for match in IPV4.finditer(text):
        try:
            address = ipaddress.ip_address(match.group())
        except ValueError:
            continue
        if any(address in network for network in DOC_IPV4):
            continue
        if (
            address.is_private or address.is_loopback or address.is_link_local
            or address.is_reserved or address.is_unspecified or address.is_multicast
            or address in ipaddress.ip_network((0x64400000, 10))
        ):
            return True

    for match in IPV6.finditer(text):
        try:
            address = ipaddress.ip_address(match.group())
        except ValueError:
            continue
        if address in DOC_IPV6:
            continue
        if (
            address.is_private or address.is_loopback or address.is_link_local
            or address.is_reserved or address.is_unspecified or address.is_multicast
        ):
            return True
    return False


def findings_for(name: str, data: bytes) -> list[tuple[int, str]]:
    # A staged binary file is rejected: this text scanner cannot certify it.
    if b"\0" in data:
        return [(1, "archivo binario no inspeccionable")]
    text = data.decode("utf-8", "replace")
    findings: list[tuple[int, str]] = []
    for number, line in enumerate(text.splitlines(), 1):
        for match in CREDENTIAL_ASSIGNMENT.finditer(line):
            value = match.group(1).strip().strip("\"'")
            normalized = value.lower()
            if normalized and normalized not in PLACEHOLDERS and not normalized.startswith("${"):
                findings.append((number, "posible credencial o identificador de red asignado"))
                break
        if HARDWARE_ID_PATTERN.search(line):
            findings.append((number, "posible dirección MAC"))
        if is_sensitive_ip(line):
            findings.append((number, "posible dirección IP privada o local"))
    # Keep output stable and avoid duplicate categories on the same line.
    return sorted(set(findings))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--worktree", action="store_true",
        help="revisar archivos rastreados y no ignorados del árbol de trabajo",
    )
    args = parser.parse_args()
    try:
        files = candidate_files(args.worktree)
    except (RuntimeError, OSError) as exc:
        print(f"ERROR: no fue posible inspeccionar Git: {exc}", file=sys.stderr)
        return 2

    findings: list[tuple[str, int, str]] = []
    for name, data in files:
        for line, category in findings_for(name, data):
            findings.append((name, line, category))

    if findings:
        print("ERROR: la revisión encontró contenido que requiere atención; no se muestran valores.")
        for name, line, category in findings:
            print(f"  {name}:{line}: {category}")
        print("No continúes con el commit hasta retirar el dato o verificar el falso positivo.")
        return 1

    scope = "árbol de trabajo" if args.worktree else "contenido staged"
    print(f"OK: {len(files)} archivo(s) revisado(s) en {scope}; no se detectaron patrones sensibles.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
