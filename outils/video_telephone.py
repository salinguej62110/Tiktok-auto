import cairocffi as C, math, subprocess, sys, numpy as np, wave
W,H,F=1080,1920,30
INK=(.07,.08,.10);WH=(1,.99,.96);PK=(1,.42,.72);GR=(.10,.50,.30);LG=(.66,.95,.62);YE=(1,.86,.25);CR=(.98,.36,.30);BW=(.12,.42,.80);WD=(.55,.35,.18)
D=[2.5,4.5,4.5,2.5]
ST=[0,2.5,7.0,11.5,14.0]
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
def key(c,x,y,kind,press):
    s=1-.10*press;c.save();c.translate(x,y);ci(c,0,9,66,INK,.35);c.scale(s,s)
    ci(c,0,0,66,INK);c.set_line_join(1)
    if kind=='up':
        c.move_to(0,-30);c.line_to(32,20);c.line_to(-32,20);c.close_path();fl(c,WH)
    else:
        c.set_line_width(10);c.new_sub_path();c.arc(0,0,29,0,7);c.set_source_rgb(1,.6,.85);c.stroke()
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
def phone(c,x,y,k):
    box(c,x,y,360,640,60,INK);box(c,x+25,y+50,310,540,24,LG)
    for i in range(3):
        for j in range(3):box(c,x+55+i*95,y+90+j*110,80,80,20,[YE,CR,WH][(i+j)%3])
def sitter(c,x,y,s,k,lean=0):
    c.save();c.translate(x,y);c.scale(s,s);c.rotate(lean);c.set_line_cap(1);c.set_source_rgb(*k);c.set_line_width(30)
    c.move_to(0,-70);c.line_to(110,-70);c.stroke()
    c.move_to(110,-70);c.line_to(110,60);c.stroke()
    c.move_to(-5,-150);c.line_to(-60,-60);c.stroke()
    box(c,-30,-200,60,130,26,k);ci(c,0,-240,34,k);c.restore()
def hook(c,t):
    c.set_source_rgb(*GR);c.paint()
    c.save();c.translate(540,1500)
    for i in range(12):
        a=i*math.pi/6-t*.3;c.move_to(0,0);c.line_to(2200*math.cos(a),2200*math.sin(a));c.line_to(2200*math.cos(a+.26),2200*math.sin(a+.26));c.close_path();fl(c,LG,.35)
    c.restore()
    z=1.04-.04*eo(t/.18);c.save();c.translate(540,600);c.scale(z,z);c.translate(-540,-600)
    tx(c,"2 TRUCS",540,470,300,WH,mw=860,al=.5);box(c,70,520,940,250,30,INK);tx(c,"GTA 6",540,735,230,YE,al=.5)
    tx(c,"QUE TU RATES",540,970,230,WH,mw=860,al=.5);c.restore()
    ci(c,540,1450,120+6*math.sin(t*6),YE);tx(c,"?",540,1520,260,INK,al=.5)
def s1(c,t):
    c.set_source_rgb(*PK);c.paint()
    rise=eo((t-.3)/.6);y=620+(1-rise)*600
    phone(c,360,y,INK)
    if t>1.2:
        ci(c,540,y+320,90*bk((t-1.2)/.3),WH,cl(1-(t-1.2)/1.0)*.6)
    head(c,1,"FLÈCHE HAUT","OUVRE TON TÉLÉPHONE",t,WH,PK)
    foot(c,['up'],"SUR LE D-PAD","Le téléphone s'ouvre",t,1.0)
    bar2(c,0,t/D[1],WH)
def s2(c,t):
    c.set_source_rgb(*BW);c.paint()
    box(c,0,1200,W,720,0,(.08,.32,.66))
    box(c,40,1150,1000,50,10,WD)
    sitter(c,420,1150,1.25,WH,0)
    head(c,2,"MAINTIENS ROND","AU BORD D'UN QUAI",t,WH,BW)
    foot(c,['ci'],"TU T'ASSOIS","Les pieds dans l'eau",t,.6)
    bar2(c,1,t/D[2],WH)
def end(c,t):
    c.set_source_rgb(*PK);c.paint();z=1.1-.1*eo(t/.18)
    c.save();c.translate(540,800);c.scale(z,z);c.translate(-540,-800)
    tx(c,"LAQUELLE TU",540,560,260,WH,mw=860,al=.5);tx(c,"CONNAISSAIS",540,800,260,WH,mw=860,al=.5);tx(c,"PAS ?",540,1085,280,YE,al=.5);c.restore()
    y=1200+8*math.sin(t*9)
    for i in range(2):ci(c,300+i*240,y,66,INK);tx(c,str(i+1),300+i*240,y+36,96,YE,al=.5)
    tx(c,"Dis-le en commentaire",540,1385,64,WH,"Poppins",al=.5,bold=True)
S=[hook,s1,s2,end]
def frame(T):
    i=max(j for j in range(4) if ST[j]<=T+1e-6);t=T-ST[i]
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);S[i](c,t)
    return s
mode=sys.argv[1]
if mode=='s':
    times=[1.2,3.6,5.6,8.8,10.6,13.0]
    sh=C.ImageSurface(C.FORMAT_RGB24,W*3//2,H*2//2);c=C.Context(sh);c.scale(.5,.5)
    for n,T in enumerate(times):c.set_source_surface(frame(T),(n%3)*W,(n//3)*H);c.paint()
    sh.write_to_png(sys.argv[2])
else:
    out=sys.argv[2];L=ST[4];sr=44100;n=int(L*sr);a=np.zeros(n);R=np.random.default_rng(7)
    def add(at,x,g):
        i=int(at*sr);x=x[:max(0,n-i)];a[i:i+len(x)]+=x*g
    def tt(d):return np.arange(int(d*sr))/sr
    beat=.6;notes=[110,110,130.8,98]
    hq=tt(.05);hat=np.diff(R.normal(size=len(hq)),prepend=0)*np.exp(-hq*70)
    for b in range(int(L/beat)):
        t0=b*beat;q=tt(.3)
        add(t0,np.sin(2*np.pi*notes[(b//4)%4]*q)*np.exp(-q*10),.35)
        q2=tt(.12);add(t0,np.sin(2*np.pi*(523.25 if b%4 in(0,2) else 659.25)*q2)*np.exp(-q2*25),.12)
        if b%2==0:add(t0,hat,.10)
    for x in ST[1:4]:
        q=tt(.3);w=np.convolve(R.normal(size=len(q)),np.ones(12)/12,'same')*(q/.3)**2;add(x-.3,w,.7)
    a=np.tanh(a*1.1);a*=.8/abs(a).max();a[-900:]*=np.linspace(1,0,900)
    w=wave.open('/tmp/claude-0/-home-claude-tiktok-auto/61a93195-e3ef-5351-8cf8-a3491b36c5bd/scratchpad/tiktok/v_tel.wav','wb');w.setparams((1,2,sr,0,'NONE',''));w.writeframes((a*32767).astype('<i2').tobytes());w.close()
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr0 -s {W}x{H} -r {F} -i - -i /tmp/claude-0/-home-claude-tiktok-auto/61a93195-e3ef-5351-8cf8-a3491b36c5bd/scratchpad/tiktok/v_tel.wav -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart {out}'.split(),stdin=subprocess.PIPE)
    for f in range(round(L*F)):p.stdin.write(bytes(frame(f/F).get_data()))
    p.stdin.close();sys.exit(p.wait())
