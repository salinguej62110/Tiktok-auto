# "Tes etoiles ne partent pas ?" - usage : python3 outils/video_police.py s|v
import cairocffi as C, math, subprocess, sys, numpy as np, wave
W,H,F=1080,1920,30
NU=(.07,.04,.15);PR=(.23,.09,.36);RO=(.93,.27,.42);OR=(1,.58,.26);CR=(1,.96,.86);RD=(1,.18,.22);VE=(.20,.86,.50);CY=(.25,.80,.95);BL=(.20,.42,1);GD=(1,.83,.25);AS=(.13,.09,.22);GY=(.45,.40,.55)
D=[1.9,3.1,3.0,3.1,2.7,3.0,1.8]
def cl(x,a=0,b=1):return max(a,min(b,x))
def eo(x):return 1-(1-cl(x))**3
def bk(x):x=cl(x)-1;return 1+2.3*x**3+1.3*x*x
def sm(x):x=cl(x);return x*x*(3-2*x)
def mix(a,b,q):return tuple(a[i]+(b[i]-a[i])*q for i in range(3))
def fl(c,k,a=1):c.set_source_rgba(*k,a);c.fill()
def st(c,k,w,a=1):c.set_source_rgba(*k,a);c.set_line_width(w);c.stroke()
def rr(c,x,y,w,h,r):
    c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def box(c,x,y,w,h,r,k,a=1):rr(c,x,y,w,h,r);fl(c,k,a)
def ci(c,x,y,r,k,a=1):c.new_sub_path();c.arc(x,y,max(r,0),0,7);fl(c,k,a)
def po(c,p,k,a=1):
    c.new_path()
    for q in p:c.line_to(*q)
    c.close_path();fl(c,k,a)
def ln(c,p,k,w,a=1):
    c.new_path();c.set_line_cap(1);c.set_line_join(1)
    for q in p:c.line_to(*q)
    st(c,k,w,a)
def tx(c,s,x,y,z,k,font="Archivo Black",mw=None,al=0,b=False):
    c.select_font_face(font,0,int(b));c.set_font_size(z);e=c.text_extents(s)
    if mw and e[4]>mw:z*=mw/e[4];c.set_font_size(z);e=c.text_extents(s)
    c.move_to(x-e[4]*al,y);c.set_source_rgb(*k);c.show_text(s);return e[4]
def star(c,x,y,r,k,a=1,out=None,rot=0):
    c.new_path()
    for i in range(10):
        q=r*(1 if i%2==0 else .46);z=rot-math.pi/2+i*math.pi/5;c.line_to(x+q*math.cos(z),y+q*math.sin(z))
    c.close_path();c.set_line_join(1)
    if out:st(c,out,8,a)
    else:fl(c,k,a)
def tick(c,x,y,s,k):ln(c,[(x-.5*s,y),(x-.12*s,y+.4*s),(x+.55*s,y-.42*s)],k,.26*s)
def cross(c,x,y,s,k):ln(c,[(x-s,y-s),(x+s,y+s)],k,.32*s);ln(c,[(x+s,y-s),(x-s,y+s)],k,.32*s)
def ico(c,i,x,y,s,k):
    c.save();c.translate(x,y);c.scale(s,s)
    if i==0:
        for q in(-26,26):ci(c,q,-26,17,k);box(c,q-22,-4,44,46,18,k)
    elif i==1:tee(c,0,-4,.42,k)
    elif i==2:
        po(c,[(-46,8),(-30,-24),(28,-24),(46,8)],k);box(c,-56,0,112,28,10,k);ci(c,-30,28,14,k);ci(c,30,28,14,k)
    else:gun(c,0,-2,.4,k)
    c.restore()
def tee(c,x,y,s,k):
    c.save();c.translate(x,y);c.scale(s,s)
    po(c,[(-45,-90),(-75,-85),(-130,-25),(-92,12),(-68,-12),(-68,100),(68,100),(68,-12),(92,12),(130,-25),(75,-85),(45,-90),(22,-68),(-22,-68)],k);c.restore()
def gun(c,x,y,s,k):
    c.save();c.translate(x,y);c.scale(s,s);box(c,-120,-62,240,56,12,k);po(c,[(-104,-10),(-34,-10),(-58,108),(-126,108)],k);rr(c,-30,-6,64,50,18);st(c,k,13);c.restore()
def long(c,x,y,s,k):
    c.save();c.translate(x,y);c.scale(s,s);box(c,-60,-26,250,20,8,k);box(c,-90,-34,150,44,10,k);po(c,[(-88,-26),(-88,10),(-215,48),(-215,-22)],k);po(c,[(10,8),(48,8),(66,84),(26,90)],k);box(c,-40,-52,70,14,6,k);c.restore()
def car(c,x,y,s,k,roll=0,cop=None,trunk=0,wc=CY):
    c.save();c.translate(x,y);c.scale(s,s)
    if cop is not None:box(c,-46,-206,46,26,7,RD if cop else BL);box(c,0,-206,46,26,7,BL if cop else RD)
    po(c,[(-150,-92),(-92,-182),(78,-182),(158,-92)],k);po(c,[(-122,-98),(-82,-164),(-14,-164),(-14,-98)],wc);po(c,[(6,-98),(6,-164),(68,-164),(124,-98)],wc)
    if trunk:
        c.save();c.translate(-150,-98);c.rotate(trunk);box(c,-128,-10,130,18,8,k);c.restore()
        box(c,-280,-90,126,20,2,NU)
    rr(c,-290,-78 if trunk else -102,590,82 if trunk else 106,26);fl(c,k)
    if trunk:box(c,-150,-102,450,60,20,k)
    if cop is not None:box(c,-120,-70,250,44,8,CR);tx(c,"POLICE",5,-34,40,NU,al=.5)
    box(c,268,-76,32,26,8,GD);box(c,-290,-68,22,30,6,RD)
    for w in(-180,185):
        ci(c,w,6,58,NU);ci(c,w,6,30,CR)
        for j in range(3):
            a=roll+j*math.pi/3;ln(c,[(w-26*math.cos(a),6-26*math.sin(a)),(w+26*math.cos(a),6+26*math.sin(a))],NU,6)
    c.restore()
def guy(c,x,y,s,top,leg=NU,cap=None,run=None,d=1,sk=(.80,.56,.42),arm=0):
    c.save();c.translate(x,y);c.scale(s*d,s)
    if run is None:
        ln(c,[(-20,-120),(-22,0)],leg,38);ln(c,[(20,-120),(22,0)],leg,38);ln(c,[(-50,-235),(-66,-130)],top,28);ln(c,[(50,-235),(66,-130)] if not arm else [(50,-235),(88,-190),(128,-228)],top,28)
    else:
        a=math.sin(run)*.75
        for g in(a,-a):
            kx,ky=62*math.sin(g),-120+62*math.cos(g);b=g-.7*max(0,math.cos(run+(0 if g==a else math.pi)))
            ln(c,[(0,-120),(kx,ky),(kx+62*math.sin(b-.2),ky+62*math.cos(b-.2))],leg,36)
        for g in(-a,a):ln(c,[(0,-232),(48*math.sin(g),-232+48*math.cos(g)),(48*math.sin(g)+44*math.cos(g*.5),-232+48*math.cos(g)-14)],top,26)
    box(c,-52,-262,104,158,34,top);ci(c,0,-312,44,sk)
    if cap:c.new_path();c.arc(0,-318,47,math.pi,0);c.close_path();fl(c,cap);box(c,0,-326,82,14,7,cap)
    c.restore()
def bg(c,T,v=60,night=0):
    g=C.LinearGradient(0,0,0,1240)
    for q,k in((0,PR),(.45,(.55,.16,.42)),(.8,RO),(1,OR)):g.add_color_stop_rgb(q,*mix(k,NU,night))
    c.set_source(g);c.paint();ci(c,800,1010,190,mix(GD,NU,night),.9)
    for i in range(5):box(c,590,1010+i*36-20,420,6+i*3,0,mix(OR,NU,night))
    for i in range(9):
        x=(i*170-T*v*.35)%1530-200;h=150+(i*97)%230;box(c,x,1180-h,140,h+40,4,mix((.42,.12,.38),NU,night))
        for a in range(3):
            for b in range(int(h/60)):
                if (a*3+b*5+i)%4<2:box(c,x+20+a*40,1205-h+b*56,20,26,2,GD,.65)
    for i in range(3):
        x=(i*520+130-T*v)%1560-200;ln(c,[(x,1210),(x+10,1060),(x+34,905)],AS,18)
        for a in(-2.9,-2.3,-1.5,-.8,-.2):
            e=(x+34+130*math.cos(a),905+70*math.sin(a)+44);c.new_path();c.move_to(x+34,905);c.curve_to(x+34+70*math.cos(a),865+60*math.sin(a),e[0],e[1]-40,*e);st(c,AS,17)
    box(c,0,1190,W,730,0,AS);box(c,0,1190,W,12,0,RO)
def lum(c,T,a=.2):
    f=int(T*7)%2
    for x,k in((0,RD if f else BL),(W,BL if f else RD)):
        g=C.RadialGradient(x,900,0,x,900,760);g.add_color_stop_rgba(0,*k,a*1.9);g.add_color_stop_rgba(1,*k,0);c.set_source(g);c.paint()
def hud(c,act,t,done_at=9,n=5):
    # etoiles + 4 icones ; act = icone en cours
    for i in range(6):star(c,100+i*62,206,28,CR if i<n else GY,1 if i<n else .55)
    for i in range(4):
        ok=i<act or(i==act and t>done_at);z=1+(.05*math.sin(t*12) if i==act and not ok else 0)+(.16*math.sin(cl((t-done_at)/.3)*math.pi) if i==act else 0)
        x=70+i*220+100;y=325;c.save();c.translate(x,y);c.scale(z,z)
        if i==act:box(c,-108,-78,216,156,34,CR)
        box(c,-98,-68,196,136,26,VE if ok else RD,1 if ok or i==act or act<0 else .75)
        ico(c,i,0,0,1,NU if ok else CR)
        if ok:ci(c,78,-52,30,NU);tick(c,78,-54,30,VE)
        c.restore()
def head(c,a,b,t):
    p=bk(t/.25);c.save();c.translate(0,(1-p)*90)
    for dx,k in((7,NU),(0,CR)):
        tx(c,a,70+dx,530+dx,118,k,mw=850);tx(c,b,70+dx,665+dx,150,k if k==NU else GD,mw=850)
    c.restore()
def key(c,x,y,q,p=0):
    c.save();c.translate(x,y);c.scale(1-.12*p,1-.12*p)
    if q=='dr':
        box(c,-24,-66,48,132,12,NU);box(c,-66,-24,132,48,12,NU);box(c,18,-24,48,48,12,RD);po(c,[(32,-13),(54,0),(32,13)],CR)
    elif q=='tr':
        ci(c,0,0,64,NU);c.new_path();c.set_line_join(1);c.move_to(0,-32);c.line_to(30,20);c.line_to(-30,20);c.close_path();st(c,VE,10)
    else:box(c,-62,-48,124,96,26,NU);tx(c,q,0,19,52,CR,al=.5)
    c.restore()
def foot(c,ks,a,b,t,tp=.6,col=CR):
    y=1290+(1-bk((t-.1)/.3))*420;box(c,70,y,850,200,36,col);x=70
    for i,q in enumerate(ks):
        key(c,x+100,y+100,q,math.sin(cl((t-tp-i*.35)/.3)*math.pi));x+=150
    x=x+40 if ks else 115
    tx(c,a,x,y+88,58,NU,mw=890-x);tx(c,b,x,y+152,40,NU,"Poppins",mw=890-x,b=True)
def hook(c,t,T):
    bg(c,T,420);lum(c,T,.3)
    z=.97+.03*bk(t/.25);c.save();c.translate(500,560);c.scale(z,z);c.translate(-500,-560)
    box(c,70,165,300,104,24,GD);tx(c,"GTA 6",220,246,76,NU,al=.5)
    for i in range(5):star(c,440+i*96,218,42*(1+.1*math.sin(t*11-i)),CR if int(t*6+i)%5 else GD)
    for d,k in((8,NU),(0,CR)):tx(c,"TES ÉTOILES",70+d,430+d,150,k,mw=850);tx(c,"NE PARTENT PAS ?",70+d,560+d,150,k,mw=850)
    c.restore()
    for i in range(4):
        x=70+i*220+100;y=690+8*math.sin(t*9+i);box(c,x-98,y-68,196,136,26,RD);ico(c,i,x,y,1,CR)
    box(c,70,790,850,120,28,CR);tx(c,"EFFACE CES 4 ICÔNES",495,872,68,RD,mw=790,al=.5)
    car(c,800-60*t+8*math.sin(t*5),1330+4*math.sin(t*30),1.0,GD,T*18)
    car(c,250+40*t,1420+4*math.sin(t*28+1),1.05,NU,T*18,cop=int(t*7)%2)
def s1(c,t,T):
    bg(c,T,20);lum(c,T,.16);u=sm((t-1.05)/1.2)
    po(c,[(500,640),(250-60*u,1215),(750+60*u,1215)],GD,.30*(1-u));
    r=T*13 if t>1.05 else None
    if u<.25:c.set_dash([18,14]);ln(c,[(420,1040),(580,1040)],CR,10,1-4*u);c.set_dash([])
    guy(c,410-330*u,1225,1.25,CY,run=r,d=-1);guy(c,590+330*u,1225,1.25,OR,run=r)
    if u>.3:
        for s in(-1,1):
            x=500+s*(110+12*math.sin(t*12));ln(c,[(x-s*70,1010),(x+s*50,1010)],CR,20);ln(c,[(x+s*12,972),(x+s*50,1010),(x+s*12,1048)],CR,20)
    hud(c,0,t,1.7);head(c,"SÉPARE","TON DUO",t);foot(c,['dr','tr'],"MAINTIENS, PUIS △".replace("△","Y (XBOX)") if 0 else "DROITE + TRIANGLE","Xbox : droite + Y",t,.5)
def s2(c,t,T):
    bg(c,T,20,.15);f=t>1.45;cp=t>.7
    car(c,790,1250,.95,PR if 0 else RO,trunk=-.0+.001 if t<.2 else .9*eo((t-.2)/.3))
    x=300;ci(c,x,1010,270,CR,.14)
    fl_=1-cl(abs(t-1.5)/.18)
    guy(c,x,1240,1.5,VE if f else RD,(.16,.30,.62) if f else NU,cap=(GD if cp else RD) if not f else CY)
    if fl_>0:ci(c,x,960,340*fl_,CR,.95)
    hud(c,1,t,1.6);head(c,"CHANGE","TOUTE LA TENUE",t);foot(c,[],"PAS JUSTE LA CASQUETTE","Garde une tenue de rechange au coffre",t)
def s3(c,t,T):
    bg(c,T,20,.1);op=sm((t-1.15)/.35)
    if t<1.2:lum(c,T,.3)
    box(c,300,760,600,470,16,PR);box(c,280,745,640,40,10,GD);box(c,350,900,500,330,6,NU)
    if op<1:
        hh=330*(1-op);box(c,350,900,500,hh,4,GY)
        for i in range(int(hh/36)):box(c,350,930+i*36,500,6,0,AS,.6)
    z=1+.14*math.sin(cl((t-1.2)/.3)*math.pi);c.save();c.translate(600,842);c.scale(z,z);k=VE if op>.4 else RD;box(c,-190,-44,380,88,18,k);tx(c,"OUVERT" if op>.4 else "FERMÉ",0,24,64,NU if op>.4 else CR,al=.5);c.restore()
    p=sm((t-1.95)/.45);cx=-60+290*eo(t/.4)+340*sm((t-1.4)/.45)
    col=mix(RD,VE,p);car(c,cx,1245+3*math.sin(t*25),.8,col,cx/45)
    if t<1.35:car(c,-330-500*sm((t-.6)/.5)+250*eo(t/.3),1290,.7,NU,0,cop=int(t*7)%2)
    if 1.85<t<2.6:
        for i in range(12):
            a=i*.52;q=cl((t-1.85)/.75);ci(c,cx+290*math.cos(a)*(.5+q*.6),1150+140*math.sin(a)*(.5+q*.6),70*(1-q*.6),VE,.75*(1-q))
    hud(c,2,t,2.2);head(c,"REPEINS","TA VOITURE",t);foot(c,[],"SÈME LES FLICS D'ABORD","Pay 'n' Spray te refuse en pleine poursuite",t)
def s4(c,t,T):
    bg(c,T,20,.35)
    for i,(y,l) in enumerate([(735,"PISTOLET"),(1005,"FUSIL")]):
        o=(1-bk((t-.08-i*.14)/.3))*1000;c.save();c.translate(o,0);box(c,70,y,850,245,32,CR);tx(c,l,105,y+62,46,NU)
        u=sm((t-.65-i*.5)/.45)
        if i==0:
            c.save();c.rectangle(0,y,W,245);c.clip();c.save();c.translate(300+405*u,y+150-26*math.sin(u*3.14));c.rotate(1.45*u);gun(c,0,0,.72,RD if u<1 else NU);c.restore()
            c.restore();po(c,[(640,y+110),(790,y+110),(764,y+225),(668,y+225)],(.50,.28,.18));box(c,615,y+92,200,34,10,(.35,.18,.12))
        else:
            car(c,735,y+205,.52,CY,trunk=1.0-.95*sm((t-1.75)/.2) if t<1.95 else 0,wc=NU)
            if u<1:long(c,280+345*u,y+150-40*math.sin(u*3.0)-5*u,.72*(1-.55*u),RD)
        if t>1.15+i*.75:tick(c,870,y+52,44,VE)
        c.restore()
    hud(c,3,t,1.9);head(c,"RANGE","TON ARME",t);foot(c,['L1'],"ARME DE POING","Xbox : LB. Fusil : dans le coffre",t,.7)
def s5(c,t,T):
    bg(c,T,20)
    if t<1.6:lum(c,T,.18*(1-cl((t-1.2)/.4)))
    guy(c,250,1235,1.35,OR,arm=t>.7);
    guy(c,750,1235,1.35,(.13,.22,.50),cap=(.08,.12,.32),d=-1,arm=t<1.5);star(c,722,945,20,GD)
    if .6<t:
        z=bk((t-.6)/.2);c.save();c.translate(330,775);c.scale(max(z,.01),max(z,.01));box(c,-250,-62,500,118,34,CR);po(c,[(-70,50),(-10,50),(-60,92)],CR);tx(c,"ON SE CALME...",0,18,54,NU,mw=450,al=.5);c.restore()
    if t>1.5:
        z=bk((t-1.5)/.2);c.save();c.translate(790,775);c.scale(max(z,.01),max(z,.01));box(c,-125,-62,250,118,34,VE);po(c,[(0,50),(60,50),(20,92)],VE);tx(c,"OK.",0,20,66,NU,al=.5);c.restore()
    # une seule etoile qui saute
    c.save();c.translate(0,0);u=cl((t-1.65)/.6)
    box(c,70,165,850,220,34,NU,.75)
    for i in range(6):
        star(c,150+i*138,275,54,GY,.6,out=GY)
    if u<1:star(c,150+60*u,275-260*u*u+60*u,58*(1+.08*math.sin(t*12)),GD,1-u,rot=u*4)
    c.restore();head(c,"1 SEULE ÉTOILE ?","PARLE AU FLIC",t);foot(c,['L2'],"ARME RANGÉE, MAINTIENS","Choisis de calmer. Pas garanti à 100 %",t,.6)
def end(c,t,T):
    bg(c,T,300);lum(c,T,.25);z=.95+.05*bk(t/.25);c.save();c.translate(500,600);c.scale(z,z);c.translate(-500,-600)
    for d,k in((8,NU),(0,CR)):tx(c,"TON RECORD",70+d,430+d,150,k,mw=850);tx(c,"D'ÉTOILES ?",70+d,585+d,160,k if d else GD,mw=850)
    c.restore()
    for i in range(6):
        p=bk((t-.1-i*.09)/.2);star(c,205+(i%3)*290,760+(i//3)*230,105*max(p,0),GD if i<5 else RD);
        if p>.9:tx(c,str(i+1),205+(i%3)*290,790+(i//3)*230,76,NU if i<5 else CR,al=.5)
    box(c,70,1130,850,130,30,CR);tx(c,"DIS-LE EN COMMENTAIRE",495,1216,60,NU,mw=780,al=.5)
    car(c,250+260*t,1420+4*math.sin(t*28),.95,GD,T*18)
S=[hook,s1,s2,s3,s4,s5,end];ST=[sum(D[:i]) for i in range(len(D)+1)];L=ST[-1]
def frame(T):
    i=max(j for j in range(len(S)) if ST[j]<=T+1e-6);t=T-ST[i]
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);S[i](c,t,T);q=D[i]-t
    if i<len(S)-1 and q<.1:c.identity_matrix();c.set_source_rgba(*(RD if i%2 else BL),.85*(1-q/.1));c.paint()
    return s
def audio(p):
    sr=44100;n=int(L*sr);a=np.zeros(n);R=np.random.default_rng(11)
    def add(at,x,g):
        i=int(at*sr)
        if 0<=i<n:x=x[:n-i];a[i:i+len(x)]+=x*g
    def tt(d):return np.arange(int(d*sr))/sr
    hz=lambda m:440*2**((m-69)/12)
    def saw(f,q,h=9):return sum(np.sin(2*np.pi*f*k*q)/k*math.exp(-k*.16) for k in range(1,h))
    q=tt(.3);kick=np.sin(2*np.pi*(48*q+130*.03*(1-np.exp(-q/.03))))*np.exp(-q*11)
    q=tt(.2);cp=np.diff(R.normal(size=len(q)),prepend=0)*np.exp(-q*22)
    q=tt(.05);ht=np.diff(R.normal(size=len(q)),n=2,prepend=[0,0])*np.exp(-q*90)
    b=60/128;ch=[(33,[57,60,64,69]),(29,[57,60,65,69]),(36,[55,60,64,67]),(31,[55,59,62,67])]
    for k in range(int(L/b)+1):
        T=k*b;r,no=ch[(k//4)%4];add(T,kick,.9)
        if k%2:add(T,cp,.22)
        add(T+b/2,ht,.10)
        for h in(1,2,3):
            q=tt(b/4*.95);add(T+h*b/4,saw(hz(r),q)*np.exp(-q*7)*np.minimum(q*400,1),.34)
        for h in range(4):
            q=tt(.22);f=hz(no[(k*4+h)*3%4]+12*(1+(h==2)));add(T+h*b/4,saw(f,q,5)*np.exp(-q*15)*np.minimum(q*500,1),.10)
        if k%4==0:
            q=tt(b*4);e=np.minimum(q*4,1)*np.minimum((b*4-q)*6,1)*(.45+.55*np.minimum((q%b)*4,1))
            for m in no[:3]:add(T,(saw(hz(m)*1.003,q,6)+saw(hz(m)*.997,q,6))*e,.045)
    q=tt(1.7);f=780+260*np.sin(2*np.pi*1.7*q-1.5);add(0,np.sin(2*np.pi*np.cumsum(f)/sr)*np.minimum((1.7-q)*2,1),.10) # sirene synthetique
    for x in ST[1:-1]:
        q=tt(.2);add(x-.18,np.convolve(R.normal(size=len(q)),np.ones(8)/8,'same')*(q/.2)**2,.5)
    for i,x in enumerate([1.7,1.6,2.2,1.9,1.7]):
        for j,m in enumerate((76,81,88)):
            q=tt(.4);add(ST[i+1]+x+.06*j,np.sin(2*np.pi*hz(m)*q)*np.exp(-q*9),.17)
    a=np.tanh(a*.95);a*=.8/abs(a).max();a[-3000:]*=np.linspace(1,0,3000)
    w=wave.open(p,'wb');w.setparams((1,2,sr,0,'NONE',''));w.writeframes((a*32767).astype('<i2').tobytes());w.close()
if sys.argv[1]=='s':
    im=[0,ST[1]+.8,ST[1]+2.2,ST[2]+1.1,ST[2]+2.5,ST[3]+.7,ST[3]+2.6,ST[4]+.95,ST[4]+2.4,ST[5]+1.2,ST[5]+2.0,ST[6]+1.2]
    for g in range(2):
        sh=C.ImageSurface(C.FORMAT_RGB24,1620,1920);c=C.Context(sh);c.scale(.5,.5)
        for n,T in enumerate(im[g*6:g*6+6]):c.set_source_surface(frame(T),(n%3)*W,(n//3)*H);c.paint()
        sh.write_to_png(f'v/s{g}.png')
else:
    audio('v/p.wav')
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr0 -s {W}x{H} -r {F} -i - -i v/p.wav -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart semer-police-gta6.mp4'.split(),stdin=subprocess.PIPE)
    for f in range(round(L*F)):p.stdin.write(bytes(frame(f/F).get_data()))
    p.stdin.close();sys.exit(p.wait())
