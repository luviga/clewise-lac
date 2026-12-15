"""Write the text of each PDF in downloads/ to downloads/txt/, with a page marker per PDF page."""
import sys,glob,os,pymupdf
for f in sys.argv[1:] or glob.glob('downloads/*.pdf'):
    o='downloads/txt/'+os.path.basename(f)[:-4]+'.txt'
    if os.path.exists(o): continue
    try:
        d=pymupdf.open(f)
        with open(o,'w',encoding='utf-8') as h:
            for i,p in enumerate(d): h.write(f'\n=====PDF p.{i+1}=====\n'+p.get_text())
        print(o,len(d),os.path.getsize(o))
    except Exception as e: print('FAIL',f,e)
