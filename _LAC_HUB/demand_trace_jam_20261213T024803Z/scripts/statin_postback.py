"""Open a STATIN annual GDP table through the page's ASP.NET postback and save the returned page."""
import re, sys, html, urllib.request, urllib.parse, http.cookiejar
URL = sys.argv[3] if len(sys.argv) > 3 else "https://statinja.gov.jm/NationalAccounting/Annual/NewAnnualGDP.aspx"
node, out = sys.argv[1], sys.argv[2]
cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders = [("User-Agent", "Mozilla/5.0 (research client)")]
h = op.open(URL, timeout=60).read().decode("utf-8", "replace")
f = {k: html.unescape(v) for k, v in re.findall(r'id="(__\w+)" value="([^"]*)"', h)}
f["__EVENTTARGET"] = "ctl00$ContentPlaceHolder1$TreeView1"
f["__EVENTARGUMENT"] = node
data = urllib.parse.urlencode(f).encode()
r = op.open(urllib.request.Request(URL, data=data), timeout=90).read()
open(out, "wb").write(r)
print(len(r))
