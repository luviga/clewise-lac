import sys,re,html
sys.stdout.reconfigure(encoding='utf-8')
for f in sys.argv[1:]:
    t=open(f,encoding='utf-8',errors='replace').read()
    t=re.sub(r'(?is)<(script|style|nav|footer|header).*?</\1>',' ',t); t=re.sub(r'(?i)</(p|h\d|li|tr|div)>','\n',t)
    t=html.unescape(re.sub(r'<[^>]+>',' ',t)); t='\n'.join(x.strip() for x in t.split('\n') if x.strip())
    print('#####',f); print(re.sub(r'[ \t]+',' ',t)[:7000])
