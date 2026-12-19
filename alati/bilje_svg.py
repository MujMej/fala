import math, random, sys, os
OUT=sys.argv[1]
STEM="#7d8a6a"; WOOD="#7b5a3a"; LEAF="#66705e"; LEAF2="#7c9450"; DARK="#3b3a2c"
def f(x): return f"{x:.1f}"
class S:
    def __init__(s): s.p=[]
    def add(s,x): s.p.append(x)
    def stem(s,pts,col=STEM,w=2.2):
        d="M"+" ".join(f"{f(x)} {f(y)}" for x,y in pts[:1])
        if len(pts)==3: d+=f"Q{f(pts[1][0])} {f(pts[1][1])} {f(pts[2][0])} {f(pts[2][1])}"
        else: d+="".join(f"L{f(x)} {f(y)}" for x,y in pts[1:])
        s.add(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}"/>')
        s.add(f'<path d="{d}" fill="none" stroke="#ffffff" stroke-opacity=".18" stroke-width="{w*.3:.2f}" transform="translate(-.8,-.6)"/>')
    def leaf(s,x,y,L,W,ang,col=LEAF,serr=0,heart=False,vein=True):
        a=math.radians(ang); ca,sa=math.cos(a),math.sin(a)
        n=24; left=[];right=[]
        for i in range(n+1):
            t=i/n
            w=W*(math.sin(math.pi*t)**(0.7 if not heart else 0.5))*(1.25-0.5*t if heart else 1)
            if serr and 0.08<t<0.95: w*=1+serr*(1 if i%2 else -0.6)
            left.append((t*L,w/2)); right.append((t*L,-w/2))
        pts=left+right[::-1]
        P=[(x+u*ca-v*sa,y+u*sa+v*ca) for u,v in pts]
        s.add('<polygon points="'+" ".join(f"{f(a)},{f(b)}" for a,b in P)+f'" fill="{col}" stroke="{DARK}" stroke-opacity=".35" stroke-width=".6"/>')
        if vein: s.add(f'<path d="M{f(x)} {f(y)}L{f(x+L*.9*ca)} {f(y+L*.9*sa)}" stroke="#e5e8dc" stroke-opacity=".55" stroke-width=".9"/>')
    def circle(s,x,y,r,fill,stroke=DARK,sw=.6,op=1):
        s.add(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-opacity=".4" stroke-width="{sw}"/>')
    def ellipse(s,x,y,rx,ry,ang,fill):
        s.add(f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(ry)}" transform="rotate({ang:.0f} {f(x)} {f(y)})" fill="{fill}" stroke="{DARK}" stroke-opacity=".4" stroke-width=".6"/>')
    def petals(s,x,y,n,r,w,fill,center,cr):
        for i in range(n):
            a=360/n*i; s.ellipse(x+math.cos(math.radians(a))*r*.55,y+math.sin(math.radians(a))*r*.55,r*.55,w,a,fill)
        s.circle(x,y,cr,center)
    def svg(s,lat):
        return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 520"><defs></defs><g stroke-linejoin="round" stroke-linecap="round">'+"".join(s.p)+f'<text x="30" y="510" font-family="Georgia,serif" font-style="italic" font-size="13" fill="#3b3a2c" fill-opacity=".7">{lat}</text></g></svg>'
random.seed(7)
def kopriva():
    s=S(); s.stem([(200,505),(203,300),(198,80)],STEM,2.6)
    for i,y in enumerate(range(450,110,-48)):
        L=78-i*6; W=L*.62
        s.leaf(200,y,L,W,-160+i*3,LEAF,serr=.12,heart=True); s.leaf(200,y-6,L,W,-20-i*3,LEAF,serr=.12,heart=True)
        for side in (-1,1):
            for k in range(3):
                s.stem([(200,y-4),(200+side*(14+k*6),y+18+k*10)],"#a3ab86",1.0)
                for j in range(4): s.circle(200+side*(14+k*6)*(j+1)/4,y-4+(22+k*10)*(j+1)/4,1.6,"#b8bf98")
    return s.svg("Urtica dioica")
def cicak():
    s=S()
    for ang,L in [(-150,150),(-30,150),(-120,120),(-60,125)]: s.leaf(200,470,L,L*.8,ang,"#7a8466",serr=.05,heart=True)
    s.stem([(200,505),(200,300),(196,140)],"#8a6a5a",2.8)
    for a,(x2,y2) in [(0,(130,170)),(0,(270,150)),(0,(210,90))]:
        s.stem([(200,300),(x2,y2)],"#8a6a5a",1.6)
    for x,y in [(130,170),(270,150),(210,90),(160,120),(250,205)]:
        s.circle(x,y,15,"#8d9a6c")
        for k in range(14):
            a=math.radians(k*360/14); s.add(f'<path d="M{f(x+math.cos(a)*15)} {f(y+math.sin(a)*15)}q{f(math.cos(a)*6)} {f(math.sin(a)*6)} {f(math.cos(a+1)*3)} {f(math.sin(a+1)*3)}" fill="none" stroke="#5f6b44" stroke-width="1"/>')
        for k in range(9): s.ellipse(x-8+k*2,y-14,1.6,6,-30+k*7,"#9a5fa8")
    s.stem([(160,120),(196,200)],"#8a6a5a",1.4); s.stem([(250,205),(200,250)],"#8a6a5a",1.4)
    return s.svg("Arctium lappa")
def ruzmarin():
    s=S()
    for (x1,y1),(xc,yc),(x2,y2) in [((200,505),(195,320),(160,90)),((200,500),(225,330),(260,110)),((198,500),(180,380),(110,220)),((202,500),(240,400),(300,250))]:
        s.stem([(x1,y1),(xc,yc),(x2,y2)],WOOD,2.2)
        for t in [i/22 for i in range(3,22)]:
            x=(1-t)**2*x1+2*(1-t)*t*xc+t*t*x2; y=(1-t)**2*y1+2*(1-t)*t*yc+t*t*y2
            dx=2*(1-t)*(xc-x1)+2*t*(x2-xc); dy=2*(1-t)*(yc-y1)+2*t*(y2-yc); base=math.degrees(math.atan2(dy,dx))
            for side in (-1,1): s.leaf(x,y,22,4.2,base+side*55,"#4f5d4a",vein=False)
        for k in range(3): s.ellipse(x2+k*5-5,y2-6-k*5,4.5,3,20*k,"#a9b8e0")
    return s.svg("Salvia rosmarinus")
def menta():
    s=S()
    for x0,x1,top in [(200,200,120),(190,150,170),(210,255,160)]:
        s.stem([(x0,505),(x1,top)],"#7a6a7a",2.2)
        n=6
        for i in range(n):
            t=(i+1)/(n+1); x=x0+(x1-x0)*t; y=505+(top-505)*t
            L=48-i*4
            s.leaf(x,y,L,L*.55,-150+i*4,"#5f7a52",serr=.1); s.leaf(x,y-3,L,L*.55,-30-i*4,"#5f7a52",serr=.1)
        for k in range(10): s.circle(x1+(k%2)*4-2,top-6-k*5,3.3,"#c7a8d8")
    return s.svg("Mentha × piperita")
def hajducka():
    s=S()
    tops=[(150,150),(200,120),(250,150),(180,175),(225,175)]
    s.stem([(200,505),(200,220)],STEM,2.4)
    for x,y in tops: s.stem([(200,230),(x,y)],STEM,1.3)
    for y in range(470,250,-45):
        for side in (-1,1):
            ang=-90+side*55; a=math.radians(ang); L=60
            s.stem([(200,y),(200+math.cos(a)*L,y+math.sin(a)*L)],LEAF2,1.2)
            for j in range(1,9):
                px=200+math.cos(a)*L*j/9; py=y+math.sin(a)*L*j/9
                for sd in (-1,1): s.stem([(px,py),(px+math.cos(a+sd*1.2)*7,py+math.sin(a+sd*1.2)*7)],LEAF2,1.0)
    for x,y in tops:
        for k in range(12):
            a=k*2.4; r=3+k*1.3; s.circle(x+math.cos(a)*r,y+math.sin(a)*r*.6,3.2,"#f4f1e8")
    return s.svg("Achillea millefolium")
def bokvica():
    s=S()
    for ang in [-160,-140,-120,-60,-40,-20,-100,-80]: s.leaf(200,480,120+abs(ang+90)*.3,18,ang,"#66705e")
    for x,top in [(170,170),(205,130),(240,185),(150,230)]:
        s.stem([(200,480),(x,top)],"#8a8a6a",1.5)
        s.ellipse(x,top-12,6,16,0,"#5a4a3a")
        for k in range(8): s.stem([(x-6,top-6+k*0),(x-11,top-8)],"#f4f1e8",.8) if k==0 else None
        for k in range(10):
            a=math.radians(k*36); s.add(f'<path d="M{f(x+math.cos(a)*6)} {f(top-4+math.sin(a)*3)}l{f(math.cos(a)*6)} {f(math.sin(a)*3)}" stroke="#f4f1e8" stroke-width="1"/>')
    return s.svg("Plantago lanceolata")
def sipak():
    s=S()
    s.stem([(150,505),(160,260),(300,120)],WOOD,2.6); s.stem([(155,380),(110,250),(90,160)],WOOD,2)
    for (x,y) in [(170,300),(205,230),(250,175),(130,300),(105,220)]:
        for k in range(2): s.add(f'<path d="M{f(x+k*6)} {f(y)}l5 -2l-2 5z" fill="#8a5a3a"/>')
    for (x,y,a) in [(180,330,-30),(230,210,-60),(120,280,-150),(270,160,-20)]:
        ar=math.radians(a); s.stem([(x,y),(x+math.cos(ar)*60,y+math.sin(ar)*60)],STEM,1.1)
        for j in range(3):
            px=x+math.cos(ar)*(18+j*18); py=y+math.sin(ar)*(18+j*18)
            for sd in (-1,1): s.leaf(px,py,20,11,a+sd*60,LEAF,serr=.12)
        s.leaf(x+math.cos(ar)*60,y+math.sin(ar)*60,20,11,a,LEAF,serr=.12)
    for (x,y) in [(300,125),(290,150),(95,165),(110,190),(260,200)]:
        s.ellipse(x,y,9,13,20,"#c8392e"); s.add(f'<path d="M{f(x-3)} {f(y-13)}l-3 -6M{f(x)} {f(y-13)}l0 -7M{f(x+3)} {f(y-13)}l3 -6" stroke="#3b3a2c" stroke-width="1"/>')
    s.petals(150,215,5,26,9,"#f2c6cf","#e2b23a",5)
    return s.svg("Rosa canina")

def pelin():
    s=S(); s.stem([(200,505),(200,120)],"#9aa08a",2.2)
    for y in range(470,250,-40):
        for side in (-1,1):
            a=math.radians(-90+side*60); L=55
            s.stem([(200,y),(200+math.cos(a)*L,y+math.sin(a)*L)],"#aab2a0",1.4)
            for j in range(1,5):
                px=200+math.cos(a)*L*j/5; py=y+math.sin(a)*L*j/5
                for sd in (-1,1): s.leaf(px,py,16,6,math.degrees(a)+sd*50,"#b9c0ae",vein=False)
    for (x2,y2) in [(150,170),(250,170),(170,130),(230,130),(200,110)]:
        s.stem([(200,250),(x2,y2)],"#9aa08a",1.2)
        for k in range(6): s.circle(x2+(k%2)*6-3,y2+k*12-30,3.2,"#e3c95a")
    return s.svg("Artemisia absinthium")
def smreka():
    s=S(); s.stem([(110,505),(170,300),(300,120)],WOOD,3)
    for t in [i/9 for i in range(1,9)]:
        x=(1-t)**2*110+2*(1-t)*t*170+t*t*300; y=(1-t)**2*505+2*(1-t)*t*300+t*t*120
        for side in (-1,1):
            a=math.radians(-60+side*70); L=70*(1-t*.5)
            ex,ey=x+math.cos(a)*L,y+math.sin(a)*L
            s.stem([(x,y),(ex,ey)],WOOD,1.4)
            for j in range(1,13):
                px=x+(ex-x)*j/13; py=y+(ey-y)*j/13
                for sd in (-1,1): s.stem([(px,py),(px+math.cos(a+sd*1.0)*7,py+math.sin(a+sd*1.0)*7)],"#3f5a3a",1.2)
    for (x,y) in [(200,300),(250,230)]:
        s.ellipse(x,y+30,11,28,8,"#8a5a3a")
        for k in range(6): s.add(f'<path d="M{f(x-10)} {f(y+10+k*8)}q10 4 20 0" fill="none" stroke="#5a3a22" stroke-width=".9"/>')
    return s.svg("Picea abies")
def bor():
    s=S(); s.stem([(140,505),(180,320),(260,140)],WOOD,3.2)
    for (x,y) in [(165,400),(185,320),(210,250),(240,180),(258,145)]:
        for k in range(9):
            a=math.radians(-160+k*17); L=60
            s.stem([(x,y),(x+math.cos(a)*L,y+math.sin(a)*L)],"#4f6b3f",1.3)
            s.stem([(x,y),(x+math.cos(a+.05)*L*.95,y+math.sin(a+.05)*L*.95)],"#5f7b4f",1.0)
    s.ellipse(120,360,14,24,-20,"#8a6a4a")
    for k in range(5): s.add(f'<path d="M{f(108)} {f(345+k*8)}l24 4" stroke="#5a3a22" stroke-width=".9"/>')
    return s.svg("Pinus sylvestris")

for k,fn in [("pelin",pelin),("smreka",smreka),("bor",bor),("kopriva",kopriva),("cicak",cicak),("ruzmarin",ruzmarin),("menta",menta),("hajducka",hajducka),("bokvica",bokvica),("sipak",sipak)]:
    open(os.path.join(OUT,k+".svg"),"w").write(fn())
print("ok")
