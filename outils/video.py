import cairocffi as C, math, subprocess, sys, numpy as np, wave
W,H,F=1080,1920,30
INK=(.06,.07,.13);WH=(1,.98,.93);YE=(1,.84,.12);CO=(1,.33,.29);TE=(.05,.62,.60);BL=(.13,.27,.86);LB=(.60,.82,.98);PU=(.36,.16,.62);OR=(1,.55,.13)
D=[1.5,2.5,3,2.5,2.5,3,1.5]
def cl(x,a=0,b=1):return max(a,min(b,x))
def eo(x):x=cl(x);return 1-(1-x)**3
def bk(x):x=cl(x)-1;return 1+2.3*x**3+1.3*x*x
def sm(x):x=cl(x);return x*x*(3-2*x)
def rr(c,x,y,w,h,r):
    c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def fl(c,k,a=1):c.set_source_rgba(*k,a);c.fill()
def box(c,x,y,w,h,r,k,a=1):rr(c,x,y,w,h,r);fl(c,k,a)
def ci(c,x,y,r,k,a=1):c.new_sub_path();c.arc(x,y,max(r,0),0,7);fl(c,k,a)
def tx(c,s,x,y,z,k,font="Anton",mw=None,al=0,bold=False):
    c.select_font_face(font,0,1 if bold else 0);c.set_font_size(z);e=c.text_extents(s)
    if mw and e[4]>mw:z*=mw/e[4];c.set_font_size(z);e=c.text_extents(s)
    c.move_to(x-e[4]*al,y);c.set_source_rgb(*k);c.show_text(s);return e[4]
def person(c,x,y,s,k,lean=0):
    c.save();c.translate(x,y);c.scale(s,s);c.rotate(lean)
    c.set_line_cap(1);c.set_source_rgb(*k);c.set_line_width(26)
    for q in(-20,20):c.move_to(0,-90);c.line_to(q,0);c.stroke()
    box(c,-32,-190,64,115,28,k);ci(c,0,-228,34,k);c.restore()
def carside(c,k,win=LB,head=None):
    c.move_to(-170,-95);c.curve_to(-140,-190,-110,-205,-60,-205);c.line_to(60,-205);c.curve_to(110,-205,140,-150,175,-95);c.close_path();fl(c,k)
    c.move_to(-130,-100);c.curve_to(-110,-170,-95,-180,-60,-180);c.line_to(55,-180);c.curve_to(90,-180,115,-140,135,-100);c.close_path();p=c.copy_path();fl(c,win)
    if head is not None:
        c.save();c.append_path(p);c.clip();ci(c,25,-128+head,27,INK);box(c,-10,-103+head,70,90,25,INK);c.restore()
    box(c,-6,-182,12,85,2,k);box(c,-300,-110,600,115,40,k);box(c,262,-85,40,28,10,YE);box(c,-300,-85,28,28,10,CO if k!=CO else WH)
    for x in(-185,185):ci(c,x,8,62,INK);ci(c,x,8,28,WH)
def cartop(c,k,door):
    box(c,-95,-210,190,420,60,k);box(c,-75,-105,150,75,22,INK);box(c,-75,95,150,55,20,INK);box(c,-70,-20,140,105,14,WH,.25)
    for x in(-65,65):ci(c,x,-192,15,YE)
    c.save();c.translate(92,-60);c.rotate(-door);box(c,-9,0,18,125,8,WH if door>.05 else k);c.restore()
def key(c,x,y,kind,press):
    s=1-.10*press;c.save();c.translate(x,y);ci(c,0,9,66,INK,.35);c.scale(s,s)
    ci(c,0,0,66,INK);c.set_line_width(10);c.set_line_join(1)
    if kind=='sq':c.rectangle(-25,-25,50,50);c.set_source_rgb(1,.6,.85);c.stroke()
    elif kind=='ci':c.new_sub_path();c.arc(0,0,29,0,7);c.set_source_rgb(1,.45,.42);c.stroke()
    else:tx(c,kind,0,19,52,WH,al=.5)
    c.restore()
def bar(c,n,p,k):
    for i in range(5):
        x=70+i*158;box(c,x,150,146,14,7,k,.25)
        f=1 if i<n else(p if i==n else 0)
        if f>.05:box(c,x,150,146*f,14,7,k)
def head(c,n,l1,l2,t,k,k2):
    o=(1-eo(t/.22))*-160
    c.save();c.translate(o,0);box(c,70,205,150,150,28,k);tx(c,str(n),145,333,140,k2,al=.5);c.restore()
    tx(c,l1,250+o*1.4,338,150,k,mw=690);tx(c,l2,70+o*1.8,558,190,k,mw=870)
def foot(c,keys,a,b,t,tp):
    y=1330+(1-bk((t-.12)/.3))*260;box(c,70,y,850,170,40,WH)
    x=160
    for q in keys:key(c,x,y+82,q,1 if tp<t<tp+.35 else 0);x+=140
    x-=60 if keys else 55
    tx(c,a,x+5,y+78,56,INK,mw=885-x);tx(c,b,x+5,y+134,38,INK,"Poppins",mw=885-x,bold=True)
def hook(c,t):
    c.set_source_rgb(*YE);c.paint()
    c.save();c.translate(540,1500)
    for i in range(12):
        a=i*math.pi/6+t*.35;c.move_to(0,0);c.line_to(2200*math.cos(a),2200*math.sin(a));c.line_to(2200*math.cos(a+.26),2200*math.sin(a+.26));c.close_path();fl(c,OR,.55)
    c.restore()
    z=1.04-.04*eo(t/.18);c.save();c.translate(500,650);c.scale(z,z);c.translate(-500,-650)
    tx(c,"5 ASTUCES",500,470,300,INK,mw=860,al=.5);box(c,70,520,860,250,30,INK);tx(c,"GTA 6",500,735,230,YE,al=.5)
    tx(c,"QUE TU RATES",500,970,230,CO if 0 else INK,mw=860,al=.5);c.restore()
    c.save();c.translate(480,1400+6*math.sin(t*40));c.rotate(-.07*math.sin(t*4+1));c.scale(1.25,1.25);carside(c,CO,head=0);c.restore()
def s1(c,t):
    c.set_source_rgb(*CO);c.paint();box(c,150,600,690,1320,0,INK)
    for i in range(-1,8):box(c,560,600+((i*230+t*1500)%1610)-150,18,120,6,WH,.8)
    box(c,0,0,W,600,0,CO)
    d=eo((t-.85)/.12)*1.25*(1-sm((t-1.7)/.4));hit=cl((t-.9)/.7)
    c.save();c.translate(380,960+8*math.sin(t*22));cartop(c,YE,d);c.restore()
    x=650+(260*eo(hit));y=1180-190*eo(t/.8)+hit*260
    c.save();c.translate(x,y);c.rotate(hit*7);box(c,-22,-105,44,210,20,TE);box(c,-62,-60,124,16,8,TE);ci(c,0,5,42,WH);box(c,-50,10,100,48,24,WH);c.restore()
    if 0<hit<.45:
        c.save();c.translate(640,1000);c.rotate(.2);r=130*bk(hit/.2)
        for i in range(20):
            q=r*(1 if i%2 else .55);a=i*math.pi/10;c.line_to(q*math.cos(a),q*math.sin(a))
        c.close_path();fl(c,WH);tx(c,"BAM !",0,28,80*max(.05,cl(hit/.15)),CO,al=.5);c.restore()
    head(c,1,"TA PORTIÈRE","EST UNE ARME",t,WH,CO);foot(c,['sq'],"EN CONDUISANT","Xbox : touche X",t,.8)
def s2(c,t):
    c.set_source_rgb(*BL);c.paint();box(c,0,1180,W,740,0,INK)
    for i,(x,h) in enumerate([(0,330),(190,430),(400,290),(600,470),(830,360)]):
        box(c,x,1180-h,180,h,0,(.09,.19,.66))
        for a in range(3):
            for b in range(3):box(c,x+28+a*46,1210-h+b*70,26,36,3,YE,.35 if (a+b+i)%3 else .8)
    px=-420+1700*sm((t-.7)/2.0)
    f=int(t*8)%2;ci(c,px,850,230,CO if f else LB,.28)
    c.save();c.translate(px,1090);c.scale(.8,.8);carside(c,WH,INK);box(c,-60,-240,60,36,8,CO if f else LB);box(c,0,-240,60,36,8,LB if f else CO);c.restore()
    c.save();c.translate(500,1210);c.scale(1.3,1.3);carside(c,YE,LB,head=110*sm((t-.65)/.22));c.restore()
    head(c,2,"PLANQUE-TOI","DANS TA VOITURE",t,WH,BL);foot(c,['ci'],"MAINTIENS, À L'ARRÊT","Si les flics ne t'ont pas identifié",t,.55)
def s3(c,t):
    c.set_source_rgb(*PU);c.paint();g=cl((t-.7)/.25);box(c,0,0,W,H,0,INK,.6*g)
    c.save();c.rectangle(0,600,W,1320);c.clip()
    for i in range(4):
        r=((t-.7)*620-i*170)
        if r>0:
            c.new_sub_path();c.arc(490,950,r,0,7);c.set_line_width(12);c.set_source_rgba(*YE,cl(1-r/800)*.8);c.stroke()
    c.restore()
    def k(d):return YE if (t-.7)*900>d else (.24,.10,.44)
    person(c,490,1080,1.15,WH)
    a=k(250);box(c,120,820,150,250,10,a);ci(c,245,950,11,INK)
    a=k(300);box(c,700,970,190,110,14,a);ci(c,795,1025,34,INK);tx(c,"$",795,1046,56,a,al=.5)
    a=k(330);box(c,690,730,210,130,16,a);box(c,712,752,166,86,8,INK)
    head(c,3,"REPÈRE","TOUT AUTOUR",t,WH,PU);foot(c,['L3','R3'],"MODE FOCUS","Les 2 sticks en même temps",t,.6)
def s4(c,t):
    c.set_source_rgb(*TE);c.paint();ci(c,790,790,120,YE);box(c,0,1190,W,740,0,(.02,.40,.40))
    q=sm((t-.75)/.75);sh=6*math.sin(t*45)*(0<q<.98)
    an=math.pi*(1-q)
    low=max(x*math.sin(an)+y*math.cos(an) for x,y in[(-225,55),(225,55),(-185,70),(185,70),(-60,-205),(60,-205),(-290,-100),(290,-100),(-290,0),(290,0)])*1.05
    c.save();c.translate(560+sh,1200-low);c.rotate(an);c.scale(1.05,1.05);carside(c,CO);c.restore()
    px=90+90*eo((t-.3)/.4)*1
    person(c,px,1195,1.2,WH,.22)
    if t>1.5:
        for i in range(3):ci(c,330+i*230,1190,40*eo((t-1.5)/.3),WH,cl(1-(t-1.5)/.5)*.8)
    head(c,4,"VOITURE","RETOURNÉE ?",t,WH,TE);foot(c,['sq'],"AVANCE + MAINTIENS","Ça marche aussi pour les bateaux",t,.65)
def s5(c,t):
    c.set_source_rgb(*WH);c.paint();c.save();c.rectangle(0,590,W,700);c.clip();c.set_source_rgb(.85,.86,.84);c.paint()
    z=1+.05*t;c.translate(490,940);c.scale(z,z);c.rotate(-.12);c.translate(-490,-940)
    dk={(1,1),(3,2),(2,0),(4,1),(0,2)}
    for i in range(-1,6):
        for j in range(-1,5):
            d=(i,j) in dk;x=40+i*195;y=600+j*185
            p=1+.07*math.sin(t*9)*(d and t>.7);w=150*p;h=140*p
            box(c,x+75-w/2,y+70-h/2,w,h,14,BL if d else LB)
    if t>.6:
        k=int(cl((t-.6)/.75,0,2.99));x,y=[(1,1),(3,2),(4,1)][k];u=((t-.6)%.75)
        X=40+x*195+75;Y=600+y*185+75-90*(1-bk(u/.2))
        c.move_to(X,Y);c.line_to(X-40,Y-70);c.line_to(X+40,Y-70);c.close_path();fl(c,CO);ci(c,X,Y-92,50,CO);ci(c,X,Y-92,19,WH)
    c.restore()
    head(c,5,"LIS LES COULEURS","DE LA MAP",t,INK,WH)
    y=1330+(1-bk((t-.12)/.3))*260;box(c,70,y,850,170,40,INK)
    box(c,105,y+27,50,50,10,BL);tx(c,"BLEU FONCÉ : TU PEUX ENTRER",180,y+72,50,WH,mw=700)
    box(c,105,y+95,50,50,10,LB);tx(c,"BLEU CLAIR : C'EST FERMÉ",180,y+140,50,WH,mw=700)
def end(c,t):
    c.set_source_rgb(*CO);c.paint();z=1.1-.1*eo(t/.18)
    c.save();c.translate(500,800);c.scale(z,z);c.translate(-500,-800)
    tx(c,"LAQUELLE TU",500,560,260,WH,mw=860,al=.5);tx(c,"CONNAISSAIS",500,800,260,WH,mw=860,al=.5);tx(c,"PAS ?",500,1085,280,YE,al=.5);c.restore()
    y=1200+8*math.sin(t*9)
    for i in range(5):ci(c,150+i*170,y,66,INK);tx(c,str(i+1),150+i*170,y+36,96,YE,al=.5)
    tx(c,"Dis-le en commentaire",490,1385,64,WH,"Poppins",al=.5,bold=True)
S=[hook,s1,s2,s3,s4,s5,end];ST=[sum(D[:i]) for i in range(8)]
def frame(T):
    i=max(j for j in range(7) if ST[j]<=T+1e-6);t=T-ST[i]
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);S[i](c,t)
    if 1<=i<=5:bar(c,i-1,t/D[i],INK if i==5 else WH)
    return s
if sys.argv[1]=='s':
    im=[(0,),(2.6,),(5.6,),(8.4,),(9.75+.35,),(13.6,),(15.5,)]
    sh=C.ImageSurface(C.FORMAT_RGB24,W*4//2,H*2//2);c=C.Context(sh);c.scale(.5,.5)
    for n,(T,) in enumerate(im+[(10.9,)]):c.set_source_surface(frame(T),(n%4)*W,(n//4)*H);c.paint()
    sh.write_to_png('v/s.png')
else:
    L=ST[7];sr=44100;n=int(L*sr);a=np.zeros(n);R=np.random.default_rng(1)
    def add(at,x,g):
        i=int(at*sr);x=x[:max(0,n-i)];a[i:i+len(x)]+=x*g
    def tt(d):return np.arange(int(d*sr))/sr
    q=tt(.28);kick=np.sin(2*np.pi*(48*q+90*.035*(1-np.exp(-q/.035))))*np.exp(-q*11)
    q=tt(.2);cp=np.diff(R.normal(size=len(q)),prepend=0)*np.exp(-q*24)
    q=tt(.05);ht=np.diff(R.normal(size=len(q)),prepend=0)*np.exp(-q*90)
    nt=[55,55,65.4,49]
    for b in range(int(L*2)):
        add(b*.5,kick,.8);add(b*.5+.25,ht,.18)
        if b%2:add(b*.5,cp,.22)
        f=nt[(b//4)%4]
        for h in(0,.25,.375):
            q=tt(.2);add(b*.5+h,np.tanh(2.5*np.sin(2*np.pi*f*q)+np.sin(4*np.pi*f*q))*np.exp(-q*9)*np.minimum(q*200,1),.26)
        q=tt(.18);m=[4,6,8,6][b%4];add(b*.5+.25,np.sign(np.sin(2*np.pi*f*m*q))*np.exp(-q*18),.05)
    for x in ST[1:7]:
        q=tt(.3);w=np.convolve(R.normal(size=len(q)),np.ones(12)/12,'same')*(q/.3)**2;add(x-.3,w,.7)
    q=tt(.3);add(ST[1]+.9,np.convolve(R.normal(size=len(q)),np.ones(25)/25,'same')*np.exp(-q*14),2.2)
    a=np.tanh(a*1.1);a*=.8/abs(a).max();a[-900:]*=np.linspace(1,0,900)
    w=wave.open('v/a.wav','wb');w.setparams((1,2,sr,0,'NONE',''));w.writeframes((a*32767).astype('<i2').tobytes());w.close()
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr0 -s {W}x{H} -r {F} -i - -i v/a.wav -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart v/tmp.mp4'.split(),stdin=subprocess.PIPE)
    for f in range(round(L*F)):p.stdin.write(bytes(frame(f/F).get_data()))
    p.stdin.close();sys.exit(p.wait())
