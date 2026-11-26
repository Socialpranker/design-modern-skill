"""Check liveness of URLs: HTTP status, final URL after redirects, page title.
Input: text file with one URL per line, JSONL with a "url" field, or a .md file (markdown links). Output: TSV to stdout.
403/429/503 from bot protection is reported as BLOCKED, not dead."""
import concurrent.futures as cf
import json
import re
import subprocess
import sys

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"


def urls_from(path):
    if path.endswith(".md"):
        yield from re.findall(r"\]\((https?://[^)\s]+)\)", open(path, errors="ignore").read())
        return
    for line in open(path, errors="ignore"):
        line = line.strip()
        if not line:
            continue
        if line.startswith("{"):
            try:
                yield json.loads(line)["url"]
            except Exception:
                continue
        else:
            yield line


def check(url):
    try:
        out = subprocess.run(
            ["curl", "-sL", "--max-time", "20", "-A", UA, "-o", "-", "-w", "\n__META__%{http_code} %{url_effective}", url],
            capture_output=True, timeout=30,
        ).stdout.decode("utf-8", "ignore")
    except subprocess.TimeoutExpired:
        return url, "TIMEOUT", "", ""
    body, _, meta = out.rpartition("\n__META__")
    code, _, final = meta.partition(" ")
    m = re.search(r"<title[^>]*>(.*?)</title>", body, re.S | re.I)
    title = re.sub(r"\s+", " ", m.group(1)).strip()[:70] if m else ""
    if code == "000":
        verdict = "NO_CONNECT"
    elif code in ("403", "429", "503") or "challenge-platform" in body or "Just a moment" in title:
        verdict = "BLOCKED"
    elif code.startswith("2"):
        verdict = "OK"
    else:
        verdict = f"HTTP_{code}"
    return url, verdict, final, title


if __name__ == "__main__":
    urls = list(dict.fromkeys(urls_from(sys.argv[1])))
    with cf.ThreadPoolExecutor(12) as ex:
        for url, verdict, final, title in ex.map(check, urls):
            print(f"{verdict}\t{url}\t{final if final.rstrip('/') != url.rstrip('/') else ''}\t{title}")
