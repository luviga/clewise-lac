# text of every downloaded PDF with page marks, into downloads/txt (ignored by Git)
import fitz,glob,os
os.makedirs('downloads/txt',exist_ok=True)
for f in sorted(glob.glob('downloads/*.pdf')):
    o='downloads/txt/'+os.path.basename(f)[:-4]+'.txt'
    if os.path.exists(o): continue
    try:
        d=fitz.open(f); t=[]
        for i,p in enumerate(d): t.append(f'\n=====PDFPAGE {i+1}=====\n'+p.get_text(sort=True))
        open(o,'w',encoding='utf8').write(''.join(t)); print(os.path.basename(f),len(d),'pages',sum(map(len,t)),'chars')
    except Exception as e: print(f,'ERR',e)
