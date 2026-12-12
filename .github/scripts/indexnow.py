#!/usr/bin/env python3
"""IndexNow submitter for https://legion-factory.dev (GitHub Pages).

Modes:
  changed  submit URLs from sitemap.xml that are new or whose <lastmod> changed
           compared with the sitemap of the previous commit (--base).
           If the sitemap itself did not change, HTML pages touched between
           --base and --head are added (covers edits where lastmod was not bumped).
  all      submit every URL in sitemap.xml.

Only URLs that are live (HTTP 200) and not marked noindex are sent.
Exit code is non-zero only on an IndexNow error response, so a failed ping is visible.
"""
import argparse, json, os, re, subprocess, sys, time, urllib.request, urllib.error
import xml.etree.ElementTree as ET

HOST = "legion-factory.dev"
BASE_URL = "https://" + HOST
ENDPOINT = "https://api.indexnow.org/indexnow"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def find_key():
    for name in sorted(os.listdir(".")):
        if re.fullmatch(r"[0-9a-f]{32}\.txt", name):
            key = open(name, encoding="utf-8").read().strip()
            if key == name[:-4]:
                return key
    sys.exit("IndexNow key file <32 hex>.txt not found in repo root")


def parse_sitemap(text):
    root = ET.fromstring(text)
    out = {}
    for u in root.findall("s:url", NS):
        loc = (u.findtext("s:loc", default="", namespaces=NS) or "").strip()
        lm = (u.findtext("s:lastmod", default="", namespaces=NS) or "").strip()
        if loc:
            out[loc] = lm
    return out


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def valid_commit(ref):
    return bool(ref) and not re.fullmatch(r"0+", ref) and git("rev-parse", "--verify", "--quiet", ref + "^{commit}") is not None


def path_to_url(p):
    if p == "index.html":
        return BASE_URL + "/"
    if p.endswith("/index.html"):
        return BASE_URL + "/" + p[: -len("index.html")]
    return BASE_URL + "/" + p


def http_get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "legion-factory-indexnow/1.0", "Cache-Control": "no-cache"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return 0, str(e)


def wait_live(key, want_sitemap, timeout=600):
    """Wait until GitHub Pages serves this commit: key file and sitemap match the repo."""
    deadline = time.time() + timeout
    while True:
        ks, kb = http_get(f"{BASE_URL}/{key}.txt?v={int(time.time())}")
        ss, sb = http_get(f"{BASE_URL}/sitemap.xml?v={int(time.time())}")
        if ks == 200 and kb.strip() == key and ss == 200 and sb.strip() == want_sitemap.strip():
            print("Live site matches this commit.")
            return True
        if time.time() > deadline:
            print(f"WARNING: live site did not match within {timeout}s (key status {ks}, sitemap status {ss}); continuing.")
            return False
        time.sleep(15)


def eligible(url):
    st, body = http_get(url)
    if st != 200:
        return False, f"HTTP {st}"
    if re.search(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', body, re.I):
        return False, "noindex"
    return True, "ok"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["changed", "all"], default="changed")
    ap.add_argument("--base", default="")
    ap.add_argument("--head", default="HEAD")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-wait", action="store_true")
    a = ap.parse_args()

    key = find_key()
    sitemap_text = open("sitemap.xml", encoding="utf-8").read()
    cur = parse_sitemap(sitemap_text)

    if a.mode == "all":
        urls = list(cur)
        reason = "all sitemap URLs"
    else:
        base = a.base if valid_commit(a.base) else a.head + "^"
        prev_text = git("show", f"{base}:sitemap.xml") if valid_commit(base) else None
        if prev_text is None:
            urls = list(cur)
            reason = "no previous sitemap, submitting all"
        else:
            prev = parse_sitemap(prev_text)
            urls = [u for u, lm in cur.items() if u not in prev or prev[u] != lm]
            reason = "new or changed lastmod vs previous commit"
            if prev_text.strip() == sitemap_text.strip():
                changed = git("diff", "--name-only", base, a.head) or ""
                extra = []
                for p in changed.split():
                    if p.endswith(".html") and not p.startswith("blog/_template/"):
                        u = path_to_url(p)
                        if u in cur and u not in urls:
                            extra.append(u)
                if extra:
                    urls += extra
                    reason += "; sitemap unchanged, added pages touched by the commit"
    print(f"Selection: {reason}; candidates: {len(urls)}")

    if not a.dry_run and not a.no_wait:
        wait_live(key, sitemap_text)

    send = []
    for u in urls:
        if not u.startswith(BASE_URL + "/"):
            print(f"  skip {u}: foreign host")
            continue
        ok, why = eligible(u)
        print(f"  {'send' if ok else 'skip'} {u} ({why})")
        if ok:
            send.append(u)

    if not send:
        print("Nothing to submit.")
        return 0
    payload = {"host": HOST, "key": key, "keyLocation": f"{BASE_URL}/{key}.txt", "urlList": send}
    if a.dry_run:
        print(f"Dry run: would submit {len(send)} URLs.")
        return 0
    data = json.dumps(payload).encode()
    for attempt in range(1, 4):
        req = urllib.request.Request(ENDPOINT, data=data, method="POST",
                                     headers={"Content-Type": "application/json; charset=utf-8"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                code, body = r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            code, body = e.code, e.read().decode("utf-8", "replace")
        except Exception as e:
            code, body = 0, str(e)
        print(f"IndexNow attempt {attempt}: HTTP {code} {body.strip()[:200]} (submitted {len(send)} URLs)")
        if code in (200, 202):
            return 0
        if code in (400, 403, 422):
            break
        time.sleep(30)
    return 1


if __name__ == "__main__":
    sys.exit(main())
