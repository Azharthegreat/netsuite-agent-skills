#!/usr/bin/env python3
"""Offline checker for a NetSuite OAuth 2.0 client credentials JWT assertion.

Decodes the header and payload (no signature check, no network) and reports
problems against the documented rules:
  header : typ == JWT, alg in PS/ES 256/384/512, kid present
  payload: iss, scope (restlets / rest_webservices / suite_analytics), aud equals
           the account token endpoint, iat and exp integers, exp - iat < 3600

Usage: python check_jwt_claims.py token.txt [--now EPOCH]
Exit code 1 if any ERROR is found.
"""
import argparse
import base64
import json
import re
import sys
import time

ALLOWED_ALG = {"PS256", "PS384", "PS512", "ES256", "ES384", "ES512"}
ALLOWED_SCOPE = {"restlets", "rest_webservices", "suite_analytics"}
AUD_RE = re.compile(
    r"^https://([A-Za-z0-9-]+)\.suitetalk\.api\.netsuite\.com/services/rest/auth/oauth2/v1/token$"
)
MAX_LIFETIME = 3600


def b64url_decode(part):
    padded = part + "=" * (-len(part) % 4)
    return base64.urlsafe_b64decode(padded.encode("ascii"))


def decode_segment(part, label, problems):
    try:
        data = json.loads(b64url_decode(part).decode("utf-8"))
    except Exception as exc:  # noqa: BLE001 - report any decode failure
        problems.append(("ERROR", "%s is not base64url JSON (%s)" % (label, exc.__class__.__name__)))
        return None
    if not isinstance(data, dict):
        problems.append(("ERROR", "%s is not a JSON object" % label))
        return None
    return data


def check_jwt(text, now=None):
    """Return a list of (level, message). Levels: ERROR, WARN, OK."""
    problems = []
    token = text.strip()
    if "-----BEGIN" in token:
        return [("ERROR", "input looks like a PEM key or certificate, not a JWT. Do not share it.")]
    if token.lower().startswith("client_assertion="):
        token = token.split("=", 1)[1]
    parts = token.split(".")
    if len(parts) != 3:
        return [("ERROR", "a JWT has 3 dot-separated parts, found %d" % len(parts))]
    header = decode_segment(parts[0], "header", problems)
    payload = decode_segment(parts[1], "payload", problems)
    if not parts[2]:
        problems.append(("ERROR", "signature part is empty"))
    if header is None or payload is None:
        return problems

    if header.get("typ") != "JWT":
        problems.append(("ERROR", "header typ must be JWT, found %r" % header.get("typ")))
    alg = header.get("alg")
    if alg not in ALLOWED_ALG:
        problems.append(("ERROR", "header alg %r not in %s" % (alg, sorted(ALLOWED_ALG))))
    if not header.get("kid"):
        problems.append(("ERROR", "header kid (the Certificate ID from the mapping) is missing"))

    if not payload.get("iss"):
        problems.append(("ERROR", "payload iss (integration Client ID) is missing"))

    scope = payload.get("scope")
    if isinstance(scope, str):
        scopes = [s.strip() for s in scope.split(",") if s.strip()]
    elif isinstance(scope, list) and all(isinstance(s, str) for s in scope):
        scopes = scope
    else:
        scopes = None
    if not scopes:
        problems.append(("ERROR", "payload scope is missing or not a string/list"))
    else:
        bad = [s for s in scopes if s not in ALLOWED_SCOPE]
        if bad:
            problems.append(("ERROR", "unknown scope value(s): %s" % ", ".join(bad)))

    aud = payload.get("aud")
    match = AUD_RE.match(aud) if isinstance(aud, str) else None
    if not match:
        problems.append((
            "ERROR",
            "aud must be https://<accountID>.suitetalk.api.netsuite.com/services/rest/auth/oauth2/v1/token, found %r" % (aud,),
        ))
    else:
        host_id = match.group(1)
        if host_id != host_id.lower():
            problems.append(("WARN", "account id in aud has upper case letters; sandbox hosts use lower case (1234567-sb1)"))
        if "_" in host_id:
            problems.append(("ERROR", "underscore in aud host; NetSuite host names use a hyphen"))

    iat, exp = payload.get("iat"), payload.get("exp")
    ints = isinstance(iat, int) and isinstance(exp, int) and not isinstance(iat, bool) and not isinstance(exp, bool)
    if not ints:
        problems.append(("ERROR", "iat and exp must be integers (seconds since epoch)"))
    else:
        life = exp - iat
        if life <= 0:
            problems.append(("ERROR", "exp is not after iat"))
        elif life >= MAX_LIFETIME:
            problems.append(("ERROR", "exp - iat = %d; NetSuite requires less than %d" % (life, MAX_LIFETIME)))
        elif life > MAX_LIFETIME - 300:
            problems.append(("WARN", "exp - iat = %d is close to the 3600 limit; clock skew can push it over" % life))
        ref = time.time() if now is None else now
        if exp < ref:
            problems.append(("WARN", "assertion already expired at the reference time"))
        if iat > ref + 60:
            problems.append(("WARN", "iat is in the future; check the clock of the machine that built it"))

    if not any(level == "ERROR" for level, _ in problems):
        problems.insert(0, ("OK", "claims match the documented structure (signature not verified)"))
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("token_file", help="file containing the JWT (one line)")
    parser.add_argument("--now", type=int, default=None, help="reference epoch seconds (default: current time)")
    args = parser.parse_args(argv)
    with open(args.token_file, "r", encoding="utf-8") as fh:
        text = fh.read()
    problems = check_jwt(text, now=args.now)
    for level, msg in problems:
        print("%-5s %s" % (level, msg))
    return 1 if any(level == "ERROR" for level, _ in problems) else 0


if __name__ == "__main__":
    sys.exit(main())
