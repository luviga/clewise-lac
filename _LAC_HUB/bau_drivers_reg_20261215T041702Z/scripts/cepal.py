"""Download the original PDF of CEPAL repository items. Usage: cepal.py name=item-uuid ..."""
import requests, sys, pathlib
sys.stdout.reconfigure(encoding='utf-8')
H = {"User-Agent": "Mozilla/5.0 (compatible; document-reader)"}; B = "https://repositorio.cepal.org/server/api/core/"
D = pathlib.Path(__file__).resolve().parents[1] / "downloads"
for a in sys.argv[1:]:
    n, u = a.split("=")
    try:
        for x in requests.get(B + f"items/{u}/bundles", headers=H, timeout=90).json()["_embedded"]["bundles"]:
            if x["name"] != "ORIGINAL": continue
            for s in requests.get(x["_links"]["bitstreams"]["href"], headers=H, timeout=90).json()["_embedded"]["bitstreams"]:
                url = B + f"bitstreams/{s['uuid']}/content"; print(n, s["name"], s["sizeBytes"], url)
                if s["name"].lower().endswith(".pdf") and not (D / f"{n}.pdf").exists():
                    (D / f"{n}.pdf").write_bytes(requests.get(url, headers=H, timeout=400).content)
    except Exception as e: print("ERR", n, e)
