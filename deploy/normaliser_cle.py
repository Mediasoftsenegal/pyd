"""Remet en forme une clé privée collée dans un secret GitHub (retours à la ligne perdus,
espaces, \\r). Lit la clé sur l'entrée standard, écrit la clé propre sur la sortie standard.
N'affiche jamais le contenu de la clé : seulement un diagnostic sur la sortie d'erreur."""
import re
import sys
import textwrap

brut = sys.stdin.read().replace("\r", "").replace("\\n", "\n").strip()
if "PuTTY-User-Key-File" in brut:
    sys.exit("Format PuTTY (.ppk) : exporter la clé au format OpenSSH (PuTTYgen > Conversions > Export OpenSSH key).")
if re.match(r"(ssh-(rsa|ed25519|dss)|ecdsa-sha2)", brut):
    sys.exit("C'est la clé PUBLIQUE (ssh-rsa ...). Il faut la clé PRIVÉE (-----BEGIN ... PRIVATE KEY-----).")
m = re.search(r"-----BEGIN ([A-Z0-9 ]+)-----(.*?)-----END \1-----", brut, re.S)
if not m:
    sys.exit(f"Bloc « -----BEGIN ... PRIVATE KEY----- / -----END ... PRIVATE KEY----- » introuvable ({len(brut)} caractères, {brut.count(chr(10)) + 1} lignes).")
type_cle, corps = m.group(1), m.group(2)
entetes = []
if "Proc-Type:" in corps:  # ancien format PEM chiffré
    for nom in ("Proc-Type", "DEK-Info"):
        e = re.search(nom + r":\s*([^\s]+(?:,[^\s]+)?)", corps)
        if e:
            entetes.append(f"{nom}: {e.group(1)}")
            corps = corps.replace(e.group(0), "")
b64 = re.sub(r"[^A-Za-z0-9+/=]", "", corps)
print(f"Clé {type_cle}, {len(b64)} caractères base64{', chiffrée' if entetes else ''}", file=sys.stderr)
sortie = [f"-----BEGIN {type_cle}-----"]
if entetes:
    sortie += entetes + [""]
sortie += textwrap.wrap(b64, 70 if "OPENSSH" in type_cle else 64)
sortie.append(f"-----END {type_cle}-----")
print("\n".join(sortie))
