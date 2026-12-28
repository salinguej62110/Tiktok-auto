import cairocffi as C, math, subprocess, sys, numpy as np, wave
W,H,F=1080,1920,30
INK=(.07,.08,.10);WH=(1,.99,.96);PK=(1,.42,.72);GR=(.10,.50,.30);LG=(.66,.95,.62);YE=(1,.86,.25);CR=(.98,.36,.30);BW=(.13,.27,.86);TE=(.05,.62,.60);PU=(.36,.16,.62)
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
def head(c,n,l1,l2,t,k,k2):
    o=(1-eo(t/.22))*-160
    c.save();c.translate(o,0);box(c,70,205,150,150,28,k);tx(c,str(n),145,333,140,k2,al=.5);c.restore()
    tx(c,l1,250+o*1.4,338,150,k,mw=690);tx(c,l2,70+o*1.8,558,190,k,mw=870)
def arrow(c,kind):
    if kind=='up':c.move_to(0,-30);c.line_to(32,20);c.line_to(-32,20)
    elif kind=='left':c.move_to(-30,0);c.line_to(20,-32);c.line_to(20,32)
    elif kind=='right':c.move_to(30,0);c.line_to(-20,-32);c.line_to(-20,32)
    c.close_path();fl(c,WH)
def key(c,x,y,kind,press):
    s=1-.10*press;c.save();c.translate(x,y);ci(c,0,9,66,INK,.35);c.scale(s,s);ci(c,0,0,66,INK)
    if kind in('up','left','right'):arrow(c,kind)
    elif kind=='ci':c.set_line_width(10);c.new_sub_path();c.arc(0,0,29,0,7);c.set_source_rgb(1,.6,.85);c.stroke()
    else:tx(c,kind,0,19,44,WH,al=.5)
    c.restore()
def foot(c,keys,a,b,t,tp):
    y=1330+(1-bk((t-.12)/.3))*260;box(c,70,y,850,170,40,WH)
    x=160
    for q in keys:key(c,x,y+82,q,1 if tp<t<tp+.35 else 0);x+=140
    x-=60 if keys else 55
    tx(c,a,x+5,y+78,56,INK,mw=885-x);tx(c,b,x+5,y+134,38,INK,"Poppins",mw=885-x,bold=True)
def bar2(c,n,p,k):
    for i in range(2):
        x=70+i*440;box(c,x,150,410,14,7,k,.25)
        f=1 if i<n else(p if i==n else 0)
        if f>.05:box(c,x,150,410*f,14,7,k)
def person(c,x,y,s,k,arm=0):
    c.save();c.translate(x,y);c.scale(s,s);c.set_line_cap(1);c.set_source_rgb(*k);c.set_line_width(26)
    for q in(-20,20):c.move_to(0,-90);c.line_to(q,0);c.stroke()
    box(c,-32,-190,64,115,28,k);ci(c,0,-228,34,k)
    c.set_line_width(22);c.move_to(-20,-160);c.line_to(arm,-110);c.stroke();c.restore()
# ---------- video NAGE ----------
def n_hook(c,t):
    c.set_source_rgb(*BW);c.paint()
    z=1.04-.04*eo(t/.18);c.save();c.translate(540,600);c.scale(z,z);c.translate(-540,-600)
    tx(c,"TU NAGES",540,470,250,WH,mw=860,al=.5);box(c,70,520,940,250,30,INK);tx(c,"TROP LENT ?",540,735,200,YE,mw=880,al=.5)
    tx(c,"VOICI L'ASTUCE",540,970,200,WH,mw=860,al=.5);c.restore()
    ci(c,540,1450,120+6*math.sin(t*6),YE);tx(c,"!",540,1520,260,INK,al=.5)
def n_s1(c,t):
    c.set_source_rgb(*TE);c.paint();box(c,0,1100,W,820,0,(.02,.40,.42))
    x=120+700*sm(t/3.6)
    c.save();c.translate(x,1060);c.rotate(.05*math.sin(t*10));c.set_source_rgb(*WH);c.set_line_cap(1)
    box(c,-120,-30,240,70,35,WH);ci(c,140,-5,44,WH);c.restore()
    for i in range(4):ci(c,x-150-i*50,1020-30*((t*3+i)%1),10,WH,.7)
    head(c,1,"CLIQUE L3","DEUX FOIS",t,WH,TE)
    foot(c,['L3'],"NAGE LE PLUS VITE","Sur l'eau, clique L3 2 fois",t,.8)
    bar2(c,0,t/4.5,WH)
def n_s2(c,t):
    c.set_source_rgb(*YE);c.paint();box(c,0,1220,W,700,0,(.95,.72,.10))
    sh=-120*sm((t-.6)/.8)
    person(c,540,1220,1.3,INK,arm=170+sh)
    ci(c,540+sh*.4,1000,150,WH,.5)
    head(c,2,"CHANGE D'ÉPAULE","EN VISÉE",t,INK,YE)
    foot(c,['L2','left'],"L2 + FLÈCHE GAUCHE","Pour tirer autour d'un mur à gauche",t,.6)
    bar2(c,1,t/4.5,INK)
def n_end(c,t):
    c.set_source_rgb(*BW);c.paint();z=1.1-.1*eo(t/.18)
    c.save();c.translate(540,800);c.scale(z,z);c.translate(-540,-800)
    tx(c,"LAQUELLE TU",540,560,260,WH,mw=860,al=.5);tx(c,"CONNAISSAIS",540,800,260,WH,mw=860,al=.5);tx(c,"PAS ?",540,1085,280,YE,al=.5);c.restore()
    y=1200+8*math.sin(t*9)
    for i in range(2):ci(c,300+i*240,y,66,INK);tx(c,str(i+1),300+i*240,y+36,96,YE,al=.5)
    tx(c,"Dis-le en commentaire",540,1385,64,WH,"Poppins",al=.5,bold=True)
# ---------- video BUTIN ----------
def b_hook(c,t):
    c.set_source_rgb(*YE);c.paint()
    z=1.04-.04*eo(t/.18);c.save();c.translate(540,600);c.scale(z,z);c.translate(-540,-600)
    tx(c,"BRAQUAGE",540,470,260,INK,mw=860,al=.5);box(c,70,520,940,250,30,INK);tx(c,"LE BUTIN",540,735,220,YE,mw=880,al=.5)
    tx(c,"TU RATES ÇA ?",540,970,220,INK,mw=860,al=.5);c.restore()
    ci(c,540,1450,120+6*math.sin(t*6),PU);tx(c,"$",540,1520,260,WH,al=.5)
def b_s1(c,t):
    c.set_source_rgb(*PU);c.paint();box(c,0,1150,W,770,0,(.24,.10,.44))
    for i in range(3):
        y=1000-200*sm((t-.2*i)/.9)
        if t>.2*i:box(c,260+i*200,y,150,140,18,YE);tx(c,"$",335+i*200,y+100,90,INK,al=.5)
    box(c,140,1020,800,200,30,INK);box(c,170,1040,260,30,10,(.4,.4,.5))
    head(c,1,"8 SACS","DANS UN VAN",t,WH,PU)
    foot(c,[],"Les motos n'en tiennent aucun","Un van en tient jusqu'à 8",t,.8)
    bar2(c,0,t/4.5,WH)
def b_s2(c,t):
    c.set_source_rgb(*GR);c.paint();box(c,0,1200,W,720,0,(.05,.35,.22))
    person(c,300,1200,1.1,WH)
    person(c,780,1200,1.1,YE)
    p=sm((t-.6)/1.0)
    x=300+480*p;y=1000-120*math.sin(math.pi*p)
    box(c,x-60,y-50,120,100,18,YE);tx(c,"$",x,y+25,80,INK,al=.5)
    head(c,2,"PASSE LE BUTIN","À TON PARTENAIRE",t,WH,GR)
    foot(c,['right','ci'],"→ PUIS ROND","Ton partenaire vend le butin",t,.6)
    bar2(c,1,t/4.5,WH)
def b_end(c,t):
    c.set_source_rgb(*YE);c.paint();z=1.1-.1*eo(t/.18)
    c.save();c.translate(540,800);c.scale(z,z);c.translate(-540,-800)
    tx(c,"LAQUELLE TU",540,560,260,INK,mw=860,al=.5);tx(c,"CONNAISSAIS",540,800,260,INK,mw=860,al=.5);tx(c,"PAS ?",540,1085,280,PU,al=.5);c.restore()
    y=1200+8*math.sin(t*9)
    for i in range(2):ci(c,300+i*240,y,66,INK);tx(c,str(i+1),300+i*240,y+36,96,YE,al=.5)
    tx(c,"Dis-le en commentaire",540,1385,64,INK,"Poppins",al=.5,bold=True)
VIDEOS={
 'nage':dict(S=[n_hook,n_s1,n_s2,n_end],D=[2.5,4.5,4.5,2.5],beat=.47,notes=[82.4,98,73.4,110],bell=(659.25,784)),
 'butin':dict(S=[b_hook,b_s1,b_s2,b_end],D=[2.5,4.5,4.5,2.5],beat=.5,notes=[65.4,58.3,77.8,87.3],bell=(523.25,698.5)),
}
vid=sys.argv[1];cfg=VIDEOS[vid];S=cfg['S'];D=cfg['D'];ST=[sum(D[:i]) for i in range(5)]
def frame(T):
    i=max(j for j in range(4) if ST[j]<=T+1e-6);t=T-ST[i]
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);S[i](c,t)
    return s
mode=sys.argv[2]
if mode=='s':
    times=[1.2,3.6,5.6,8.8,10.6,13.0]
    sh=C.ImageSurface(C.FORMAT_RGB24,W*3//2,H*2//2);c=C.Context(sh);c.scale(.5,.5)
    for n,T in enumerate(times):c.set_source_surface(frame(T),(n%3)*W,(n//3)*H);c.paint()
    sh.write_to_png(sys.argv[3])
else:
    out=sys.argv[3];L=ST[4];sr=44100;n=int(L*sr);a=np.zeros(n);R=np.random.default_rng(11)
    def add(at,x,g):
        i=int(at*sr);x=x[:max(0,n-i)];a[i:i+len(x)]+=x*g
    def tt(d):return np.arange(int(d*sr))/sr
    beat=cfg['beat'];nt=cfg['notes']
    hq=tt(.05);hat=np.diff(R.normal(size=len(hq)),prepend=0)*np.exp(-hq*60)
    for b in range(int(L/beat)):
        t0=b*beat;q=tt(.28)
        add(t0,np.sign(np.sin(2*np.pi*nt[(b//4)%4]*q))*np.exp(-q*9),.18)
        q2=tt(.14);add(t0,np.sin(2*np.pi*(cfg['bell'][0] if b%4 in(0,2) else cfg['bell'][1])*q2)*np.exp(-q2*22),.12)
        add(t0+beat/2,hat,.12)
    for x in ST[1:4]:
        q=tt(.3);w=np.convolve(R.normal(size=len(q)),np.ones(12)/12,'same')*(q/.3)**2;add(x-.3,w,.7)
    a=np.tanh(a*1.1);a*=.8/abs(a).max();a[-900:]*=np.linspace(1,0,900)
    base='/tmp/claude-0/-home-claude-tiktok-auto/61a93195-e3ef-5351-8cf8-a3491b36c5bd/scratchpad/tiktok/'
    w=wave.open(base+f'a_{vid}.wav','wb');w.setparams((1,2,sr,0,'NONE',''));w.writeframes((a*32767).astype('<i2').tobytes());w.close()
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr0 -s {W}x{H} -r {F} -i - -i {base}a_{vid}.wav -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart {out}'.split(),stdin=subprocess.PIPE)
    for f in range(round(L*F)):p.stdin.write(bytes(frame(f/F).get_data()))
    p.stdin.close();sys.exit(p.wait())
