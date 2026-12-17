# STATIN tree tables: press the tree node (ASP.NET postback), then open the frame the page points to
import re,html,requests,sys
from urllib.parse import urljoin
s=requests.Session(); s.headers['User-Agent']='Mozilla/5.0'
def get(url,node,out):
    h=s.get(url,timeout=90).text
    f={k:html.unescape(v) for k,v in re.findall(r'id="(__\w+)" value="([^"]*)"',h)}
    f['__EVENTTARGET']='ctl00$ContentPlaceHolder1$TreeView1'; f['__EVENTARGUMENT']=node
    r=s.post(url,data=f,timeout=120).text
    fr=[html.unescape(x) for x in re.findall(r'<iframe[^>]*src="([^"]+)"',r)]
    print(out,len(r),fr[:3])
    t=r
    for x in fr:
        if 'google' in x: continue
        q=s.get(urljoin(url,x),timeout=120); t=q.text; print('  frame',q.status_code,len(t)); break
    open('downloads/statin/'+out+'.html','w',encoding='utf8').write(t)
    rows=re.findall(r'<tr.*?</tr>',t,re.S)
    for rr in rows[:400]:
        c=[re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',x))).strip() for x in re.findall(r'<t[dh].*?</t[dh]>',rr,re.S)]
        c=[x for x in c if x]
        if c and (len(sys.argv)<2 or re.search(sys.argv[1],' '.join(c),re.I)): print('   ',c[:16])
A="https://statinja.gov.jm/NationalAccounting/Annual/NewAnnualGDP.aspx"
get(A,r'sALL ANNUAL GDP TABLES\Main Aggregates & Value Added Tables\50','t50')
get(A,r'sALL ANNUAL GDP TABLES\Main Aggregates & Value Added Tables\48','t48')
P="https://statinja.gov.jm/Demo_SocialStats/PopulationStats.aspx"
get(P,r'sPOPULATION TABLES\Population Totals by Both Sexes\20667','pop_mid')
get(P,r'sPOPULATION TABLES\Population Totals by Both Sexes\20666','pop_end')
