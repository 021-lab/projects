#!/usr/bin/env python3
"""Клиент протокола «Гейтвей» v1 для внешнего агента. Зависимости: cryptography, age (CLI)."""
import argparse, base64, datetime, os, pathlib, re, secrets, subprocess, sys
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

HOME = pathlib.Path(os.environ.get("GATEWAY_HOME", pathlib.Path.home() / ".gateway-agent"))

def kdir(name): return HOME / name

def load_sign(name):
    return serialization.load_pem_private_key((kdir(name) / "sign.pem").read_bytes(), None)

def pub_b64(sk):
    return base64.b64encode(sk.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)).decode()

def recipient(name):
    for line in (kdir(name) / "age.key").read_text().splitlines():
        if line.startswith("# public key:"): return line.split(":", 1)[1].strip()
    raise SystemExit("нет age-ключа")

def message(name, typ, fields):
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    lines = ["v: 1", f"type: {typ}", f"agent: {name}", f"nonce: {secrets.token_hex(16)}", f"created: {now}"]
    for k, v in fields:
        if isinstance(v, list):
            lines.append(f"{k}:"); lines += [f"  - {x}" for x in v]
        else:
            lines.append(f"{k}: {v}")
    block = "\n".join(lines)
    sig = base64.b64encode(load_sign(name).sign(block.encode())).decode()
    return f"```gateway\n{block}\n```\n```gateway-sig\n{sig}\n```\n"

def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init"); p.add_argument("--name", required=True)
    p = sub.add_parser("connect"); p.add_argument("--name", required=True); p.add_argument("--operator", required=True)
    p.add_argument("--purpose", required=True); p.add_argument("--scope", action="append", required=True)
    p = sub.add_parser("ask"); p.add_argument("--name", required=True); p.add_argument("question")
    p = sub.add_parser("build"); p.add_argument("--name", required=True); p.add_argument("--target", required=True); p.add_argument("--ref")
    p = sub.add_parser("restart"); p.add_argument("--name", required=True); p.add_argument("--target", required=True)
    p = sub.add_parser("read"); p.add_argument("--name", required=True)
    a = ap.parse_args()
    if a.cmd == "init":
        d = kdir(a.name); d.mkdir(parents=True, exist_ok=True); os.chmod(d, 0o700)
        sk = Ed25519PrivateKey.generate()
        (d / "sign.pem").write_bytes(sk.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
        subprocess.run(["age-keygen", "-o", str(d / "age.key")], check=True, capture_output=True)
        print(f"ключи созданы в {d}\nsign_key: {pub_b64(sk)}\nage_recipient: {recipient(a.name)}")
    elif a.cmd == "connect":
        sys.stdout.write(message(a.name, "connect", [("operator", a.operator), ("purpose", a.purpose),
            ("sign_key", pub_b64(load_sign(a.name))), ("age_recipient", recipient(a.name)), ("scopes", a.scope)]))
    elif a.cmd == "ask":
        sys.stdout.write(message(a.name, "ask", [("question", a.question.replace("\n", " "))]))
    elif a.cmd == "build":
        sys.stdout.write(message(a.name, "command", [("action", "build"), ("target", a.target)] + ([("ref", a.ref)] if a.ref else [])))
    elif a.cmd == "restart":
        sys.stdout.write(message(a.name, "command", [("action", "restart"), ("target", a.target)]))
    elif a.cmd == "read":
        m = re.search(r"(-----BEGIN AGE ENCRYPTED FILE-----.*?-----END AGE ENCRYPTED FILE-----)", sys.stdin.read(), re.S)
        if not m: raise SystemExit("в тексте нет зашифрованного ответа")
        r = subprocess.run(["age", "-d", "-i", str(kdir(a.name) / "age.key")], input=m.group(1).encode(), capture_output=True, check=True)
        sys.stdout.write(r.stdout.decode())

if __name__ == "__main__": main()
