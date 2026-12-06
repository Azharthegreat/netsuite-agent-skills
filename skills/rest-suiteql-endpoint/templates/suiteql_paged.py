#!/usr/bin/env python3
"""Page through SuiteQL results over NetSuite REST web services.

Python 3.8+, standard library only. No credentials live in this file: you supply
`auth_headers(method, url)`, which returns the headers your authentication needs
(an OAuth 2.0 bearer token, or a TBA Authorization header signed for that exact
method and URL).

Endpoint: POST https://<accountid>.suitetalk.api.netsuite.com/services/rest/query/v1/suiteql?limit=N&offset=M
Header:   Prefer: transient (required)
Body:     {"q": "<SuiteQL>", "params": [...]}

Usage as a module:
    from suiteql_paged import iter_rows
    for row in iter_rows("tstdrv1234567.suitetalk.api.netsuite.com",
                         "SELECT id, tranid FROM transaction WHERE type = ? ORDER BY id",
                         params=["SalesOrd"], auth_hook=my_hook):
        ...

Usage as a script (after you replace auth_headers below):
    python suiteql_paged.py tstdrv1234567.suitetalk.api.netsuite.com query.sql > rows.jsonl

Read-only. SuiteQL over REST returns at most 100,000 results. Use a unique ORDER BY
so rows are not repeated or skipped between pages.
"""
import argparse
import json
import random
import sys
import time
import urllib.error
import urllib.request

CEILING = 100000          # Oracle: SuiteQL through REST returns at most 100,000 results
DEFAULT_PAGE_SIZE = 1000  # Oracle's record collection default; verify the SuiteQL maximum in your account
RETRY_STATUS = (429, 500, 502, 503, 504)
HOST_SUFFIX = ".suitetalk.api.netsuite.com"


class SuiteQLError(Exception):
    """Raised for a non-retryable HTTP error, an exhausted retry budget or a paging fault."""


def auth_headers(method, url):
    """Placeholder auth hook. Replace it, or pass your own as auth_hook.

    Return a dict such as {"Authorization": "Bearer " + token}. Read the token from
    an environment variable or a secret store at call time. Never hard-code it.
    """
    raise NotImplementedError(
        "Supply auth_hook(method, url) -> dict of headers. No credentials are stored in this template."
    )


def _delay(attempt, retry_after=None):
    if retry_after:
        try:
            return min(float(retry_after), 60.0)
        except ValueError:
            pass
    return min(2 ** (attempt - 1), 30) + random.random()


def _describe(status, raw):
    """Short error text: status, error codes and details, never headers or the query."""
    try:
        body = json.loads(raw)
    except ValueError:
        return "HTTP %s: %s" % (status, raw[:200])
    parts = []
    for d in body.get("o:errorDetails", []) or []:
        parts.append("%s: %s" % (d.get("o:errorCode", "?"), d.get("detail", "")))
    return "HTTP %s %s" % (status, "; ".join(parts) if parts else (body.get("title") or ""))


def _post(url, body, auth_hook, opener, sleep, max_attempts):
    data = json.dumps(body).encode("utf-8")
    for attempt in range(1, max_attempts + 1):
        headers = {
            "Prefer": "transient",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        headers.update(auth_hook("POST", url))
        request = urllib.request.Request(url, data=data, method="POST", headers=headers)
        try:
            with opener(request, timeout=120) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            raw = err.read().decode("utf-8", "replace")
            if err.code in RETRY_STATUS and attempt < max_attempts:
                sleep(_delay(attempt, err.headers.get("Retry-After") if err.headers else None))
                continue
            raise SuiteQLError(_describe(err.code, raw)) from None
        except (urllib.error.URLError, TimeoutError) as err:
            if attempt < max_attempts:
                sleep(_delay(attempt))
                continue
            raise SuiteQLError("network error: %s" % err) from None
    raise SuiteQLError("retry budget exhausted")


def iter_rows(host, query, params=None, page_size=DEFAULT_PAGE_SIZE, max_rows=None,
              auth_hook=auth_headers, opener=urllib.request.urlopen, sleep=time.sleep,
              max_attempts=5):
    """Yield one dict per result row. Stops when the server says there is no more."""
    if not host.endswith(HOST_SUFFIX) or "/" in host or " " in host:
        raise ValueError("host must look like <accountid>%s (no scheme, no path)" % HOST_SUFFIX)
    limit = page_size
    offset = 0
    yielded = 0
    body = {"q": query}
    if params:
        body["params"] = list(params)
    while True:
        if offset >= CEILING:
            raise SuiteQLError(
                "reached the %d result ceiling for SuiteQL over REST; slice the query by key range "
                "or use SuiteAnalytics Connect" % CEILING
            )
        url = "https://%s/services/rest/query/v1/suiteql?limit=%d&offset=%d" % (host, limit, offset)
        page = _post(url, body, auth_hook, opener, sleep, max_attempts)
        items = page.get("items") or []
        count = page.get("count", len(items))
        total = page.get("totalResults")
        for item in items:
            yield item
            yielded += 1
            if max_rows is not None and yielded >= max_rows:
                return
        has_more = page.get("hasMore")
        if has_more is None:
            # Oracle's SuiteQL sample has no hasMore: fall back to totalResults, then to a full page.
            has_more = (offset + count < total) if total is not None else (count >= limit)
        if not has_more:
            return
        if count == 0:
            raise SuiteQLError("empty page but more results were announced; stopping to avoid a loop")
        if count < limit:
            if offset != 0:
                raise SuiteQLError("short page mid-stream (count %d, limit %d); the server changed page size" % (count, limit))
            # The server returned fewer rows than asked for: use its page size so offsets stay divisible by limit.
            limit = count
        offset += count


def main(argv=None):
    parser = argparse.ArgumentParser(description="Page through SuiteQL results over REST (read only).")
    parser.add_argument("host", help="<accountid>.suitetalk.api.netsuite.com (sandbox: 1234567-sb1.suitetalk...)")
    parser.add_argument("query_file", help="file that holds the SuiteQL text")
    parser.add_argument("--params-file", help="JSON file with a list of bound parameters")
    parser.add_argument("--limit", type=int, default=DEFAULT_PAGE_SIZE)
    parser.add_argument("--max-rows", type=int)
    args = parser.parse_args(argv)
    with open(args.query_file, "r", encoding="utf-8") as handle:
        query = handle.read().strip()
    params = None
    if args.params_file:
        with open(args.params_file, "r", encoding="utf-8") as handle:
            params = json.load(handle)
    try:
        for row in iter_rows(args.host, query, params=params, page_size=args.limit, max_rows=args.max_rows):
            sys.stdout.write(json.dumps(row) + "\n")
    except NotImplementedError as err:
        sys.stderr.write("%s\n" % err)
        return 2
    except (SuiteQLError, ValueError) as err:
        sys.stderr.write("error: %s\n" % err)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
