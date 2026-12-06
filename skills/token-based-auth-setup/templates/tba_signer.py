#!/usr/bin/env python3
"""Build a NetSuite Token-Based Authentication Authorization header (OAuth 1.0a, HMAC-SHA256).

Python 3.8+, standard library only. Offline: it signs strings and never opens a connection.
No credentials live in this file. Pass them in from a secret store or the environment.

Covers REST web services (suitetalk.api.netsuite.com) and RESTlets (restlets.api.netsuite.com), where the
realm is NOT part of the signature base string. It is not for SOAP, which signs a different string.

Oracle: "The Signature for Web Services and RESTlets" and "The Authorization Headers".
TBA cannot be used to create new integrations from NetSuite 2027.1. Prefer OAuth 2.0 for new work.
"""
import base64
import hashlib
import hmac
import os
import secrets
import time
import urllib.parse


def rawurlencode(value):
    """RFC 3986 percent encoding, like PHP rawurlencode: only A-Z a-z 0-9 - . _ ~ stay as they are."""
    return urllib.parse.quote(str(value), safe="")


def base_string(method, url, oauth_params):
    """Method, encoded URL without query, encoded sorted parameter string. realm is never included."""
    parts = urllib.parse.urlsplit(url)
    base_url = "%s://%s%s" % (parts.scheme.lower(), parts.netloc.lower(), parts.path)
    pairs = [(k, v) for k, v in urllib.parse.parse_qsl(parts.query, keep_blank_values=True)]
    pairs.extend((k, v) for k, v in oauth_params.items() if k not in ("oauth_signature", "realm"))
    encoded = sorted((rawurlencode(k), rawurlencode(v)) for k, v in pairs)
    parameter_string = "&".join("%s=%s" % (k, v) for k, v in encoded)
    return "&".join([method.upper(), rawurlencode(base_url), rawurlencode(parameter_string)])


def signature(base, consumer_secret, token_secret):
    key = (rawurlencode(consumer_secret) + "&" + rawurlencode(token_secret)).encode("utf-8")
    digest = hmac.new(key, base.encode("utf-8"), hashlib.sha256).digest()
    return base64.b64encode(digest).decode("ascii")


def build_authorization_header(method, url, realm, consumer_key, consumer_secret, token_id, token_secret,
                               nonce=None, timestamp=None):
    """Return the value for the Authorization header. Sign the exact URL you send, query string included."""
    oauth = {
        "oauth_consumer_key": consumer_key,
        "oauth_token": token_id,
        "oauth_nonce": nonce or secrets.token_hex(16),
        "oauth_timestamp": str(timestamp if timestamp is not None else int(time.time())),
        "oauth_signature_method": "HMAC-SHA256",
        "oauth_version": "1.0",
    }
    sig = signature(base_string(method, url, oauth), consumer_secret, token_secret)
    ordered = [
        ("realm", realm),
        ("oauth_consumer_key", oauth["oauth_consumer_key"]),
        ("oauth_token", oauth["oauth_token"]),
        ("oauth_nonce", oauth["oauth_nonce"]),
        ("oauth_timestamp", oauth["oauth_timestamp"]),
        ("oauth_signature_method", oauth["oauth_signature_method"]),
        ("oauth_version", oauth["oauth_version"]),
        ("oauth_signature", sig),
    ]
    return "OAuth " + ", ".join('%s="%s"' % (k, rawurlencode(v)) for k, v in ordered)


def hook_from_env():
    """Return auth_hook(method, url) -> {"Authorization": ...} reading five environment variables.

    NS_REALM, NS_CONSUMER_KEY, NS_CONSUMER_SECRET, NS_TOKEN_ID, NS_TOKEN_SECRET.
    Matches the auth_hook signature of the rest-suiteql-endpoint template.
    """
    names = ("NS_REALM", "NS_CONSUMER_KEY", "NS_CONSUMER_SECRET", "NS_TOKEN_ID", "NS_TOKEN_SECRET")
    missing = [n for n in names if not os.environ.get(n)]
    if missing:
        raise RuntimeError("missing environment variables: " + ", ".join(missing))

    def hook(method, url):
        return {"Authorization": build_authorization_header(
            method, url, os.environ["NS_REALM"], os.environ["NS_CONSUMER_KEY"],
            os.environ["NS_CONSUMER_SECRET"], os.environ["NS_TOKEN_ID"], os.environ["NS_TOKEN_SECRET"])}

    return hook
