"""The floating title as flat vector shapes: the same 25 letters, sizes, places and colours as the 3D one.   python title_svg.py out.svg"""
import sys,os,re,math
H=os.path.dirname(os.path.abspath(__file__)); from fontTools.ttLib import TTFont; from fontTools.pens.svgPathPen import SVGPathPen; from fontTools.pens.boundsPen import BoundsPen; from fontTools.pens.transformPen import TransformPen
src=open(H+'/../build/letters.py').read(); ROWS=eval(re.search(r'ROWS=(\[.*?\)\]\)\])',src,re.S)[1]); CANDY=eval(re.search(r'CANDY=(\[.*?\])',open(H+'/../build/hub.py').read())[1])
f=TTFont(H+'/../preview/fonts/Fredoka-Bold.ttf'); gs=f.getGlyphSet(); cm=f.getBestCmap(); out=[]; k=0
for li,(w,b) in enumerate(ROWS):
    for i,(ch,(l,r,t,bt)) in enumerate(zip(w,b)):
        g=gs[cm[ord(ch)]]; a=.05*math.sin(i*2.1+li); c,s=math.cos(a),math.sin(a); rot=(c,-s,-s,-c,0,0)      # turn slightly, and flip y for the screen
        p=BoundsPen(gs); g.draw(TransformPen(p,rot)); x0,y0,x1,y1=p.bounds; sx,sy=(r-l-5)/(x1-x0),(bt-t-5)/(y1-y0)
        q=SVGPathPen(gs,lambda v:f'{v:.1f}'); g.draw(TransformPen(q,(c*sx,-s*sy,-s*sx,-c*sy,l+2.5-x0*sx-340,t+2.5-y0*sy-70))); out.append((w,i,ch,k,li,q.getCommands())); k+=1
open(sys.argv[1],'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1300 600" width="1300" height="600">'+''.join(f'<path id="{w}_{i+1}_{ch}" fill="#{CANDY[i%6]}" d="{d}"/>' for w,i,ch,k,li,d in out)+'</svg>')
