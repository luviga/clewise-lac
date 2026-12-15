"""Render part of a page: crop.py file out dpi page x0 y0 x1 y1 (fractions) [rotate]"""
import sys,pymupdf
d=pymupdf.open(sys.argv[1]); p=d[int(sys.argv[4])-1]; r=p.rect
if len(sys.argv)>9: p.set_rotation(int(sys.argv[9])); r=p.rect
x0,y0,x1,y1=map(float,sys.argv[5:9])
c=pymupdf.Rect(r.width*x0,r.height*y0,r.width*x1,r.height*y1)
p.get_pixmap(dpi=int(sys.argv[3]),clip=c).save(sys.argv[2]); print(r)
