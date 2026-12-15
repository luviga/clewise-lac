"""Write the text of each PDF given, one .txt beside it, with a page marker per PDF page."""
import sys,fitz,os
for p in sys.argv[1:]:
    d=fitz.open(p)
    with open(os.path.splitext(p)[0]+'.txt','w',encoding='utf-8') as f:
        for i,pg in enumerate(d,1): f.write(f'\n=====PAGE {i}=====\n'+pg.get_text(sort=True))
    print(os.path.basename(p),len(d))
