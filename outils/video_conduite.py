# "Ta voiture roule toute seule" - usage : python3 outils/video_conduite.py s|v
# Vue de dessus, un seul long travelling : la camera file d'une scene a l'autre.
import cairocffi as C, math, subprocess, sys, numpy as np, wave
W,H,F=1080,1920,30
SA=(.99,.87,.62);SD=(.93,.77,.50);RT=(.25,.27,.36);RD=(.19,.21,.29);WH=(1,1,1);SG=(0,.42,.30);SE=(.10,.70,.78);FO=(.75,.96,.95)
VI=(.42,.20,.95);LI=(.76,1,.20);RO=(1,.25,.32);JA=(1,.80,.10);NO=(.08,.09,.15);BO=(.13,.38,.95);SK=(.72,.47,.33);PV=(.13,.55,.28)
D=[2.0,4.0,3.5,2.8,3.0,1.8];ST=[sum(D[:i]) for i in range(len(D)+1)];L=ST[-1];TR=.3
FT="Archivo Black"
def cl(x,a=0,b=1):return max(a,min(b,x))
def eo(x):return 1-(1-cl(x))**3
def bk(x):x=cl(x)-1;return 1+2.3*x**3+1.3*x*x
def sm(x):x=cl(x);return x*x*(3-2*x)
def fl(c,k,a=1):c.set_source_rgba(*k,a);c.fill()
def st(c,k,w,a=1):c.set_source_rgba(*k,a);c.set_line_width(w);c.stroke()
def rr(c,x,y,w,h,r):
    c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def box(c,x,y,w,h,r,k,a=1):rr(c,x,y,w,h,r);fl(c,k,a)
def ci(c,x,y,r,k,a=1):c.new_sub_path();c.arc(x,y,max(r,0),0,7);fl(c,k,a)
def ln(c,p,k,w,a=1):
    c.new_path();c.set_line_cap(1);c.set_line_join(1)
    for q in p:c.line_to(*q)
    st(c,k,w,a)
def po(c,p,k,a=1):
    c.new_path()
    for q in p:c.line_to(*q)
    c.close_path();fl(c,k,a)
def tx(c,s,x,y,z,k,font=FT,mw=None,al=0,b=False):
    c.select_font_face(font,0,int(b));c.set_font_size(z);e=c.text_extents(s)
    if mw and e[4]>mw:z*=mw/e[4];c.set_font_size(z);e=c.text_extents(s)
    c.move_to(x-e[4]*al,y);c.set_source_rgb(*k);c.show_text(s);return e[4]
# --- monde
V=820;CE=V*ST[2]
def cam(T):
    if T<ST[2]:return V*T
    y=CE
    for i in range(2,len(D)):
        if T>=ST[i]:y+=1920*eo((T-ST[i])/TR)
    return y
def rx(w):return 500+120*math.sin(w/520)*sm((w-1500)/700)*(1-sm((w-CE-900)/900))
def world(c,T):
    cy=cam(T);Y=lambda w:H-(w-cy)
    c.set_source_rgb(*SA);c.paint()
    P=[(rx(cy+H-y),y) for y in range(-20,H+41,20)]
    # mer a gauche
    sea=[(x-430+22*math.sin((cy+H-y)/90),y) for x,y in P]
    po(c,[(0,-20)]+[(x+26+8*math.sin(T*3),y) for x,y in sea]+[(0,H+40)],FO);po(c,[(0,-20)]+sea+[(0,H+40)],SE)
    ln(c,P,SD,610);ln(c,P,RT,560)
    for s in(-1,1):ln(c,[(x+s*258,y) for x,y in P],WH,9)
    w0=int(cy//150)*150
    for j in range(-1,15):
        w=w0+j*150;ln(c,[(rx(w),Y(w)),(rx(w+70),Y(w+70))],JA,12)
    for j in range(-1,9):
        w=int(cy//430)*430+j*430;x=rx(w)+400+30*math.sin(w);y=Y(w)
        ci(c,x+16,y+22,88,NO,.13)
        for a in range(8):
            z=a*math.pi/4+w;c.save();c.translate(x,y);c.rotate(z);po(c,[(0,-9),(60,-26),(112,0),(60,26),(0,9)],PV if a%2 else (.20,.68,.34));c.restore()
        ci(c,x,y,17,(.45,.28,.14))
def car(c,x,y,s,k,a=0,lum=0,door=0,open_=False,t=0):
    c.save();c.translate(x,y);c.rotate(a);c.scale(s,s)
    if lum:
        for q in(-48,48):po(c,[(q-16,-150),(q-70,-420),(q+70,-420),(q+16,-150)],(1,1,.7),.38*lum)
    box(c,-78,-140,168,300,40,NO,.22)
    for q in(-1,1):
        for w in(-88,88):box(c,q*76-11,w-32,22,64,8,NO)
    if door:
        c.save();c.translate(-74,-38);c.rotate(door);box(c,-10,0,18,92,8,k);c.restore()
    po(c,[(-60,-152),(60,-152),(78,-110),(78,120),(66,152),(-66,152),(-78,120),(-78,-110)],k);c.set_line_join(1)
    box(c,-14,-150,28,302,0,WH,.9)
    for q in(-56,28):box(c,q,-150,28,16,5,(1,1,.75));box(c,q,138,28,14,5,RO)
    po(c,[(-62,-38),(-50,-78),(50,-78),(62,-38)],NO)
    if open_:
        box(c,-62,-30,124,130,16,(.32,.17,.13));box(c,-54,40,50,52,12,JA);box(c,4,40,50,52,12,JA)
        c.new_sub_path();c.arc(-28,-16,22,0,7);st(c,NO,8)
        box(c,-52,14,48,44,16,WH)
        for q in(-1,1):ln(c,[(-28+q*20,30),(-28+q*42,48),(-28+q*16,66)],SK,13)
        ci(c,-28,48,25,SK);ci(c,-28,56,23,(.16,.10,.09));box(c,-46,36,16,10,4,NO);box(c,-26,36,16,10,4,NO);ln(c,[(-30,40),(-24,40)],NO,4)
    else:
        box(c,-60,-34,120,112,16,k);box(c,-60,-34,120,112,16,NO,.14);po(c,[(-54,82),(54,82),(46,112),(-46,112)],NO)
    c.restore()
def guy(c,x,y,s,a,run=0,k=WH,slide=False,cap=RO):
    c.save();c.translate(x,y);c.rotate(a);c.scale(s,s);m=math.sin(run)*26
    ci(c,8,12,44,NO,.2)
    if slide:
        ln(c,[(-14,8),(-20,70)],BO,24);ln(c,[(14,8),(24,62)],BO,24);ln(c,[(-38,0),(-66,30)],SK,16);ln(c,[(38,0),(70,-14)],SK,16)
    else:
        for q,z in((-1,m),(1,-m)):ln(c,[(q*16,0),(q*16,-z*1.4)],BO,24);ln(c,[(q*40,0),(q*42,z*1.2-6)],SK,16)
    box(c,-46,-22,92,44,22,k);ci(c,0,0,27,cap);box(c,-22,-40,44,24,10,cap);c.restore()
# --- habillage
def sign(c,l1,l2,n=None,y=165,k=SG):
    for x in(150,820):box(c,x,0,26,y+30,0,(.55,.58,.63))
    box(c,78,y+12,850,390,34,NO,.25);box(c,70,y,850,390,34,WH);box(c,82,y+12,826,366,24,k)
    x=115
    if n:ci(c,190,y+122,68,JA);tx(c,str(n),190,y+157,100,NO,al=.5);x=285
    tx(c,l1,x,y+170,150,WH,mw=880-x);tx(c,l2,115,y+335,150,WH,mw=765)
def key(c,x,y,q,on):
    s=1+.10*on;c.save();c.translate(x,y+4*on);c.scale(s,s);bg=LI if on>.5 else WH
    if q in('up','dn'):
        d=1 if q=='dn' else -1;box(c,-22,-60,44,120,10,(.55,.55,.68));box(c,-60,-22,120,44,10,(.55,.55,.68));box(c,-22,6 if d>0 else -60,44,54,10,bg);po(c,[(-13,d*26),(13,d*26),(0,d*48)],NO)
    elif q in('o','x','t'):
        ci(c,0,0,60,bg)
        if q=='o':c.new_sub_path();c.arc(0,0,28,0,7);st(c,RO,12)
        elif q=='x':ln(c,[(-24,-24),(24,24)],BO,12);ln(c,[(24,-24),(-24,24)],BO,12)
        else:c.new_path();c.set_line_join(1);c.move_to(0,-32);c.line_to(30,20);c.line_to(-30,20);c.close_path();st(c,(0,.62,.40),12)
    else:
        w=66 if len(q)<4 else 84;box(c,-w,-44,2*w,88,30,bg);tx(c,q,0,18,50 if len(q)<4 else 32,NO,al=.5,mw=138)
    c.restore()
def panel(c,ks,xb,t):
    """ks : (touche, legende, instant)"""
    y=1262+(1-bk((t-.15)/.3))*420;box(c,70,y,850,248,40,NO);n=len(ks)
    for i,(q,l,a) in enumerate(ks):
        x=495+(i-(n-1)/2)*(270 if n>2 else 330);on=1 if a<t<a+.5 else 0
        key(c,x,y+76,q,on);tx(c,l,x,y+178,34,LI if t>a else WH,"Poppins",al=.5,b=True)
        if i<n-1:ln(c,[(x+(112 if n>2 else 140),y+62),(x+(126 if n>2 else 156),y+76),(x+(112 if n>2 else 140),y+90)],JA,9)
    tx(c,xb,495,y+228,36,JA,"Poppins",al=.5,b=True,mw=790)
def zz(c,x,y,t):
    for i in range(3):
        u=(t*.8+i/3)%1;c.save();c.translate(x+70*u+14*math.sin(u*6),y-190*u);c.rotate(.2);tx(c,"Z",0,0,50+50*u,VI if i%2 else NO);c.restore()
def route(c,T,x0=130,y0=820):
    cy=cam(T);p=[]
    for y in range(-20,y0,20):w=cy+H-y;p.append((rx(w)+x0,y))
    ln(c,p,VI,44,.95);c.set_dash([4,60],-T*500);ln(c,p[::-1],WH,18);c.set_dash([])
def drive(c,T,s,yc,sx=130):
    w=cam(T)+H-yc;sl=(rx(w+20)-rx(w-20))/40;return rx(w)+sx,yc,math.atan(sl)
def traffic(c,T):
    for i,k in enumerate((BO,WH,RO)):
        y=(T*1500+i*1300)%3900-500;w=cam(T)+H-y;car(c,rx(w)-130,y,.95,k,math.pi+math.atan((rx(w+20)-rx(w-20))/40))
def hook(c,t,T):
    traffic(c,T);route(c,T,130,900);x,y,a=drive(c,T,1,1180);car(c,x,y,1.45,RO,a,open_=True);zz(c,x+135,y-60,T+.3)
    z=.97+.03*bk(t/.2);c.save();c.translate(495,360);c.scale(z,z);c.translate(-495,-360)
    for q in(150,820):box(c,q,0,26,190,0,(.55,.58,.63))
    box(c,78,177,850,560,34,NO,.25);box(c,70,165,850,560,34,WH);box(c,82,177,826,536,24,SG)
    box(c,115,205,235,84,18,JA);tx(c,"GTA 6",232,268,62,NO,al=.5);tx(c,"4 touches cachées",380,265,50,WH,"Poppins",mw=500,b=True)
    tx(c,"TA VOITURE",115,430,150,WH,mw=765);tx(c,"ROULE",115,565,150,WH,mw=360);tx(c,"TOUTE",500,565,150,WH,mw=380);tx(c,"SEULE !",115,692,150,LI,mw=560);c.restore()
def s1(c,t,T):
    traffic(c,T);route(c,T,130,850);x,y,a=drive(c,T,1,970);car(c,x,y,1.05,RO,a,open_=True)
    if t>2.3:zz(c,x+95,y-30,T)
    if t>2.2:
        z=max(.01,bk((t-2.2)/.2));c.save();c.translate(300,700);c.scale(z,z);box(c,-225,-60,450,120,60,LI);tx(c,"AUTO : ACTIVÉ",0,18,50,NO,al=.5,mw=390);c.restore()
    sign(c,"CONDUITE","AUTOMATIQUE",1)
    panel(c,[('dn',"maintiens",.6),('OPTIONS',"appuie",1.2),('o',"maintiens",1.75)],"En roulant, point GPS mis. Xbox : bas, Menu, B",t)
def s2(c,t,T):
    car(c,665,920,1.35,BO)
    u=cl((t-1.0)/.8)
    guy(c,300,1120,1.25,.95,k=JA,cap=VI);c.save();c.translate(372,1066);c.rotate(.95);box(c,-20,-38,40,70,8,NO);box(c,-15,-32,30,56,4,LI);c.restore()
    if t>.6:
        yy=720+400*(u if t<1.8 else 1);po(c,[(385,1050),(555,715),(775,yy),(555,yy)],LI,.30*(1 if t<1.9 else 1-cl((t-1.9)/.2)))
        if t<1.95:ln(c,[(548,yy),(782,yy)],LI,12)
        for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1)):
            X=665+sx*145;Y=920+sy*235;ln(c,[(X-sx*50,Y),(X,Y),(X,Y-sy*50)],LI,13)
    for i,(l,v,k) in enumerate((("ALARME","OUI",RO),("TRACEUR","OUI",RO),("VALEUR","$ $ $",SG))):
        z=bk((t-1.85-i*.2)/.22)
        if t>1.85+i*.2:
            y=615+i*112;c.save();c.translate(-(1-z)*500,0);box(c,70,y,400,98,22,WH);tx(c,l,95,y+64,42,NO,mw=205);box(c,318,y+14,138,70,16,k);tx(c,v,387,y+64,40,WH,al=.5,mw=118);c.restore()
    sign(c,"SCANNE","AVANT DE VOLER",2)
    panel(c,[('up',"maintiens, à pied",.6),('R1',"vise + maintiens",1.1)],"Xbox : haut, puis RB",t)
def s3(c,t,T):
    o=1.15*eo((t-.75)/.15)*(1-sm((t-1.6)/.3));sh=2.2*math.sin(T*70)
    for i in range(5):
        u=(T*1.6+i/5)%1;ci(c,690+(i%2)*30+20*math.sin(i+u*5),1120+130*u,14+34*u,WH,.75*(1-u))
    car(c,650+sh,920,1.35,JA,lum=.8+.2*math.sin(T*9),door=o)
    u=eo((t-.85)/.7)
    if t>.85:guy(c,530-300*u,900+90*u,1.25,-math.pi/2-.25,run=T*13 if u<.97 else 0,k=VI)
    if t>1.1:
        for i,x in enumerate((0,1)):
            a=.5+.5*math.sin(T*12-i)
            for s in(-1,1):c.new_sub_path();c.arc(650,920,265+i*55,(-.35 if s>0 else math.pi-.35)+0,(.35 if s>0 else math.pi+.35));st(c,LI,12,a)
        z=max(.01,bk((t-1.1)/.2));c.save();c.translate(300,690);c.scale(z,z);box(c,-215,-58,430,116,58,LI);tx(c,"VROUM VROUM",0,17,48,NO,al=.5,mw=360);c.restore()
    sign(c,"SORS, MOTEUR","TOUJOURS ALLUMÉ",3)
    on1=.75<t<.93;on2=1.05<t<1.23
    y=1262+(1-bk((t-.15)/.3))*420;box(c,70,y,850,248,40,NO);key(c,220,y+88,'t',on1);key(c,365,y+88,'t',on2)
    tx(c,"2 FOIS VITE",460,y+92,62,WH,mw=420);tx(c,"Xbox : Y, 2 fois",460,y+146,40,JA,"Poppins",b=True);tx(c,"Pratique pour repartir direct",495,y+218,38,LI,"Poppins",al=.5,b=True)
def s4(c,t,T):
    car(c,560,930,1.4,VI,a=math.pi/2*0+0)
    # la voiture pointe vers le haut : capot en haut ; il traverse le capot de gauche a droite
    u=cl((t-.35)/.75);v=cl((t-1.1)/.65);w=cl((t-1.75)/.7);hy=765
    if u<1:x=60+350*u;guy(c,x,hy+30-30*u,1.25,math.pi/2,run=T*17,k=RO,cap=NO)
    elif v<1:
        x=410+310*v
        for i in range(4):ln(c,[(x-90-i*22,hy-50+i*34),(x-200-i*14,hy-50+i*34)],WH,10,.9)
        guy(c,x,hy,1.25*(1+.2*math.sin(v*math.pi)),math.pi/2+.15*math.sin(v*6),k=RO,slide=True,cap=NO)
    else:x=720+90*w;guy(c,min(x,870),hy+190*w,1.25,math.pi/2+.8*w,run=T*17 if w<1 else 0,k=RO,cap=NO)
    if t>1.2:
        z=max(.01,bk((t-1.2)/.2));c.save();c.translate(285,1120);c.rotate(-.06);c.scale(z,z);box(c,-200,-62,400,124,30,LI);tx(c,"ÇA GLISSE !",0,20,54,NO,al=.5,mw=350);c.restore()
    sign(c,"GLISSE","SUR LE CAPOT",4)
    panel(c,[('L3',"sprinte",.4),('x',"au bord du capot",1.05)],"Xbox : stick gauche, puis A",t)
def end(c,t,T):
    x,y,a=560,1240,0;car(c,630,1290-60*t,1.0,RO,open_=True);zz(c,735,1270-60*t,T)
    box(c,78,177,850,420,34,NO,.25);box(c,70,165,850,420,34,WH);box(c,82,177,826,396,24,SG)
    for q in(150,820):box(c,q,0,26,165,0,(.55,.58,.63))
    tx(c,"LAQUELLE TU",115,340,150,WH,mw=765);tx(c,"IGNORAIS ?",115,510,170,LI,mw=765)
    for i in range(4):
        p=max(.01,bk((t-.2-i*.1)/.22));X=175+i*213;c.save();c.translate(X,730);c.scale(p,p);ci(c,0,0,94,JA);tx(c,str(i+1),0,46,130,NO,al=.5);c.restore()
    box(c,70,870,850,130,40,NO);tx(c,"DIS TON NUMÉRO EN COM",495,955,56,WH,al=.5,mw=780)
S=[hook,s1,s2,s3,s4,end]
def frame(T):
    i=max(j for j in range(len(S)) if ST[j]<=T+1e-6);t=T-ST[i]
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);world(c,T)
    if i>1 and t<TR:
        o=1920*eo(t/TR);c.save();c.translate(0,o);S[i-1](c,D[i-1],ST[i]-1e-3);c.restore()
        c.save();c.translate(0,o-1920);S[i](c,t,T);c.restore()
    else:S[i](c,t,T)
    return s
def audio(p):
    sr=44100;n=int(L*sr);a=np.zeros(n);R=np.random.default_rng(5)
    def add(at,x,g):
        i=int(at*sr)
        if 0<=i<n:x=x[:n-i];a[i:i+len(x)]+=x*g
    def tt(d):return np.arange(int(d*sr))/sr
    hz=lambda m:440*2**((m-69)/12)
    q=tt(.32);kick=np.sin(2*np.pi*(50*q+3.2*(1-np.exp(-q/.03))))*np.exp(-q*9)
    q=tt(.16);sn=np.diff(R.normal(size=len(q)),prepend=0)*np.exp(-q*28)+.6*np.sin(2*np.pi*210*q)*np.exp(-q*30)
    q=tt(.04);sh=np.diff(R.normal(size=len(q)),n=2,prepend=[0,0])*np.exp(-q*110)
    def mar(m,d=.5):q=tt(d);f=hz(m);return (np.sin(2*np.pi*f*q)+.35*np.sin(2*np.pi*f*4*q)*np.exp(-q*30))*np.exp(-q*9)*np.minimum(q*900,1)
    b=60/104;s=b/4;ch=[(43,[67,71,74]),(40,[67,71,76]),(36,[67,72,76]),(38,[66,69,74])]
    mel=[79,None,76,79,None,74,None,76, 79,None,83,None,81,79,None,74]
    for k in range(int(L/s)+1):
        T=k*s;m=k%16;r,no=ch[(k//16)%4]
        if m%4==0:add(T,kick,.85)
        if m in(3,6,11,14):add(T,sn,.30)
        add(T,sh,.07 if m%2 else .035)
        if m in(0,3,6,8,11,14):
            q=tt(s*2.2);f=hz(r-12 if m!=14 else r-5);add(T,np.tanh(1.8*np.sin(2*np.pi*f*2*q))*np.exp(-q*5)*np.minimum(q*300,1),.30)
        if m in(2,6,10,14):
            for x in no:
                q=tt(.16);f=hz(x);add(T,sum(np.sin(2*np.pi*f*h*q)/h for h in(1,2,3))*np.exp(-q*16)*np.minimum(q*500,1),.075)
        z=mel[m]
        if z:add(T,mar(z+(2 if (k//16)%4==3 and z==76 else 0)),.22)
    for x in ST[2:]:
        x-=0;q=tt(.35);w=np.convolve(R.normal(size=len(q)),np.ones(10)/10,'same')*np.sin(np.pi*q/.35)**2;add(x-.05,w,.6)
    def bip(at,f,g=.16):q=tt(.12);add(at,np.sin(2*np.pi*f*q)*np.exp(-q*18),g)
    for x in(.6,1.2,1.75):bip(ST[1]+x,1050)
    bip(ST[1]+2.2,1400);bip(ST[1]+2.32,1870)
    for i in range(5):bip(ST[2]+1.0+i*.16,900+i*110,.11)
    q=tt(1.5);add(ST[3]+1.05,np.tanh(3*np.sin(2*np.pi*np.cumsum(62+40*np.abs(np.sin(2*np.pi*1.1*q)))/sr))*np.minimum((1.5-q)*3,1)*np.minimum(q*20,1),.13)
    q=tt(.6);add(ST[4]+1.1,np.convolve(R.normal(size=len(q)),np.ones(5)/5,'same')*np.sin(np.pi*q/.6),.25)
    a=np.tanh(a*.95);a*=.8/abs(a).max();a[-4000:]*=np.linspace(1,0,4000)
    w=wave.open(p,'wb');w.setparams((1,2,sr,0,'NONE',''));w.writeframes((a*32767).astype('<i2').tobytes());w.close()
if sys.argv[1]=='s':
    im=[0,1.5,ST[1]+.9,ST[1]+2.0,ST[1]+3.4,ST[2]+.12,ST[2]+1.4,ST[2]+3,ST[3]+.95,ST[3]+2.2,ST[4]+.75,ST[4]+1.4,ST[4]+2.6,ST[5]+1.2]
    for g in range(2):
        sh=C.ImageSurface(C.FORMAT_RGB24,2160,1920);c=C.Context(sh);c.scale(.5,.5)
        for n,T in enumerate(im[g*8:g*8+8]):c.set_source_surface(frame(T),(n%4)*W,(n//4)*H);c.paint()
        sh.write_to_png(f'v/c{g}.png')
else:
    audio('v/c.wav')
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr0 -s {W}x{H} -r {F} -i - -i v/c.wav -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart conduite-auto-gta6.mp4'.split(),stdin=subprocess.PIPE)
    for f in range(round(L*F)):p.stdin.write(bytes(frame(f/F).get_data()))
    p.stdin.close();sys.exit(p.wait())
