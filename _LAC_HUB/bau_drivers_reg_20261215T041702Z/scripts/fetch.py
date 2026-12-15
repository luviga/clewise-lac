"""Download a document into downloads/. Usage: fetch.py <file name> <url>
Plain client; a site that refuses automated downloads is left alone and recorded in manual_downloads.csv."""
import sys, pathlib, requests
out = pathlib.Path(__file__).resolve().parents[1] / "downloads" / sys.argv[1]
try:
    r = requests.get(sys.argv[2], headers={"User-Agent": "Mozilla/5.0 (compatible; document-reader)"}, timeout=180)
    if r.status_code == 200:
        out.write_bytes(r.content)
    print(r.status_code, r.headers.get("content-type"), len(r.content), r.content[:8], out.name, r.url)
except Exception as e:
    print("ERR", sys.argv[1], str(e)[:200])
