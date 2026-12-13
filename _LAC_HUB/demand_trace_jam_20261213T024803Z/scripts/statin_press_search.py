"""List STATIN press releases for one release type and month through the page's search postback; print each release text and file name."""
import re, sys, html, urllib.request, urllib.parse, http.cookiejar
URL = "https://statinja.gov.jm/PressReleases.aspx?field1=gdpa"
survey, month = sys.argv[1], sys.argv[2]
cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders = [("User-Agent", "Mozilla/5.0 (research client)")]
h = op.open(URL, timeout=90).read().decode("utf-8", "replace")
f = {k: html.unescape(v) for k, v in re.findall(r'id="(__\w+)" value="([^"]*)"', h)}
f.update({"__EVENTTARGET": "ctl00$pageheading$btnsearch", "__EVENTARGUMENT": "",
          "ctl00$pageheading$drpsurvey": survey, "ctl00$pageheading$drpmonth": month})
r = op.open(urllib.request.Request(URL, data=urllib.parse.urlencode(f).encode()), timeout=90).read().decode("utf-8", "replace")
for m in re.finditer(r"(?s)([^<>]{20,400})</[^>]+>\s*(?:<[^>]+>\s*)*<a class=\"pressReleasebtn\" href=\"#\" data-filename='([^']+)'", r):
    print(m.group(2), "|", re.sub(r"\s+", " ", html.unescape(m.group(1))).strip()[:200])
