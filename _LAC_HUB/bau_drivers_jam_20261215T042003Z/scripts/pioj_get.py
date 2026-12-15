# PIOJ product pages: press the free "Download" button of the page (no login, no personal data asked)
import requests,re,sys,html
P={'jamaica-survey-of-living-conditions-2023-overview':'PIOJ_JSLC2023_overview','jamaica-survey-of-living-conditions-2021-overview':'PIOJ_JSLC2021_overview',
'jamaica-survey-of-living-conditions-jslc-2019-overview':'PIOJ_JSLC2019_overview','jamaica-survey-of-living-conditions-jslc-2018-overview':'PIOJ_JSLC2018_overview',
'jamaica-survey-of-living-conditions-jslc-2017-executive-summary':'PIOJ_JSLC2017_summary','jamaica-survey-of-living-conditions-jslc-parish-report-2012':'PIOJ_JSLC2012_parish',
'jamaica-survey-of-living-conditions-2023':'PIOJ_JSLC2023','jamaica-survey-of-living-conditions-2021-jslc-2021':'PIOJ_JSLC2021','jamaica-survey-of-living-conditions-jslc-2019':'PIOJ_JSLC2019',
'economic-and-social-survey-jamaica-2025-selected-indicators-overview':'PIOJ_ESSJ2025_overview','economic-and-social-survey-jamaica-2023-selected-indicators-overview':'PIOJ_ESSJ2023_overview',
'economic-and-social-survey-jamaica-2022-selected-indicators-overview':'PIOJ_ESSJ2022_overview','economic-and-social-survey-jamaica-2021-selected-indicators-overview':'PIOJ_ESSJ2021_overview',
'economic-and-social-survey-jamaica-2020-selected-indicators':'PIOJ_ESSJ2020_selected','economic-and-social-survey-jamaica-2019-selected-indicators':'PIOJ_ESSJ2019_selected','economic-and-social-survey-jamaica-2025':'PIOJ_ESSJ2025'}
s=requests.Session(); s.headers['User-Agent']='Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
for slug,n in P.items():
    u=f'https://www.pioj.gov.jm/product/{slug}/'
    try:
        t=s.get(u,timeout=90).text
        f=re.search(r'<form[^>]*somdn-download-form.*?</form>',t,flags=re.S)
        if not f:
            pr=re.search(r'<p class="price">(.*?)</p>',t,flags=re.S)
            print(n,'no free button; price:',re.sub('<[^>]+>','',pr[1]).strip() if pr else None); continue
        fields={}
        for i in re.findall(r'<input[^>]*>',f[0]):
            a=re.search(r'name="([^"]+)"',i); v=re.search(r'value="([^"]*)"',i); ty=re.search(r'type="([^"]+)"',i)
            if a: fields[a[1]]=html.unescape(v[1]) if v else ''
            if ty and ty[1] in('email','text'): print(n,'asks for',i); fields=None; break
        if fields is None: continue
        r=s.post(u,data=fields,timeout=240)
        ok=r.content[:4]==b'%PDF'
        print(n,r.status_code,r.headers.get('content-type'),len(r.content),ok,r.headers.get('content-disposition'))
        if ok: open(f'downloads/{n}.pdf','wb').write(r.content)
    except Exception as e: print(n,'ERR',e)
