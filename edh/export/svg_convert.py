"""Second half of vectors.js: turn the outlined .svg files into .pdf, .ai and .eps.   python svg_convert.py list.txt"""
import sys,os,shutil,cairosvg
from concurrent.futures import ProcessPoolExecutor
def one(l):
    s,p,a,f,e=l.split('\t'); cairosvg.svg2pdf(url=s,write_to=p); shutil.copyfile(p,a); cairosvg.svg2eps(url=f,write_to=e); bad=[]
    if b'/Subtype /Image' in open(p,'rb').read(): bad.append('pdf')
    t=open(e,'rb').read()
    if b'/ImageType' in t or b'colorimage' in t.split(b'%%EndProlog')[-1]: bad.append('eps')
    if f!=s: os.remove(f)
    return (os.path.basename(s),bad)
if __name__=='__main__':
    L=open(sys.argv[1]).read().split('\n')
    with ProcessPoolExecutor(2) as x: r=list(x.map(one,L))
    print(len(r),'converted; with pixels:',[b for b in r if b[1]])
