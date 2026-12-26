# "4 erreurs qui te coutent tout" - usage : python3 outils/video_erreurs.py s|v
import cairocffi as C, math, subprocess, sys, numpy as np, wave
W,H,F=1080,1920,30
NI=(.05,.09,.16);PA=(.97,.95,.88);MI=(.36,.93,.62);DG=(.02,.30,.22);PK=(1,.24,.47);VI=(.27,.16,.78);SK=(.35,.78,1);GR=(.10,.62,.36);GO=(1,.80,.20)
D=[1.7,3.3,2.9,3.1,3.0,1.6]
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
def tx(c,s,x,y,z,k,font="Anton",mw=None,al=0,b=False):
    c.select_font_face(font,0,int(b));c.set_font_size(z);e=c.text_extents(s)
    if mw and e[4]>mw:z*=mw/e[4];c.set_font_size(z);e=c.text_extents(s)
    c.move_to(x-e[4]*al,y);c.set_source_rgb(*k);c.show_text(s);return e[4]
def bill(c,x,y,s,r,a=1):
    c.save();c.translate(x,y);c.rotate(r);c.scale(s,s)
    box(c,-95,-48,190,96,10,GR,a);rr(c,-82,-36,164,72,6);st(c,MI,5,a);ci(c,0,0,27,MI,a)
    if a>.3:tx(c,"$",0,17,44,DG,al=.5)
    c.restore()
def tick(c,x,y,s,k):
    c.set_line_cap(1);c.set_line_join(1);c.move_to(x-.5*s,y);c.line_to(x-.12*s,y+.4*s);c.line_to(x+.55*s,y-.42*s);st(c,k,.26*s)
def cross(c,x,y,s,k,p=1):
    c.set_line_cap(1);a=cl(p*2);b=cl(p*2-1)
    if a>0:c.move_to(x-s,y-s);c.line_to(x-s+2*s*a,y-s+2*s*a);st(c,k,.3*s)
    if b>0:c.move_to(x+s,y-s);c.line_to(x+s-2*s*b,y-s+2*s*b);st(c,k,.3*s)
def head(c,n,l1,l2,t,k,bg):
    o=(1-eo(t/.2))*140
    c.save();c.translate(0,-o)
    box(c,70,165,330,84,42,k);tx(c,f"ERREUR {n}/4",235,230,56,bg,al=.5)
    tx(c,l1,70,400,150,k,mw=860);tx(c,l2,70,570,165,k,mw=860);c.restore()
def fix(c,a,b,t,at):
    if t<at:return
    x=(1-bk((t-at)/.3))*-1100
    c.save();c.translate(x,0);box(c,70,1262,860,238,36,NI);box(c,70,1250,860,238,36,MI)
    ci(c,165,1369,62,DG);tick(c,165,1367,62,MI)
    tx(c,a,255,1362,80,NI,mw=645);tx(c,b,255,1436,42,NI,"Poppins",mw=645,b=True);c.restore()
def money(v):return f"{int(v):,}".replace(","," ")+" $"
def hook(c,t):
    c.set_source_rgb(*MI);c.paint()
    for i in range(16):
        x=(i*263+90)%1080;y=1130+((i*197+t*520)%900);bill(c,x,y,1.1,math.sin(i*2.1+t*3)*.6)
    c.save();z=.96+.04*bk(t/.25);c.translate(500,650);c.scale(z,z);c.translate(-500,-650)
    box(c,70,190,360,150,24,NI);tx(c,"GTA 6",250,316,122,MI,al=.5)
    tx(c,"4 ERREURS",70,590,240,NI,mw=860);tx(c,"QUI TE COÛTENT",70,790,190,NI,mw=860)
    c.save();c.translate(500,960);c.rotate(-.04);box(c,-430,-120,860,250,24,PK);tx(c,"TOUT",0,100,240,PA,al=.5);c.restore();c.restore()
def s1(c,t):
    c.set_source_rgb(*VI);c.paint()
    q=sm((t-.6)/.9);o=sm((t-.5)/.3)
    box(c,270,1130,90,60,10,NI);box(c,640,1130,90,60,10,NI);box(c,210,640,580,510,46,NI);box(c,255,685,490,420,24,(.13,.18,.30))
    if t<1.2:
        for i in range(3):bill(c,500,1040-i*60,1.25,0,1-q)
    # porte
    c.save();c.translate(255,0);c.scale(1-.82*o,1);box(c,0,685,490,420,24,(.55,.62,.74));ci(c,245,960,80,NI);ci(c,245,960,52,GO)
    for i in range(4):
        a=i*math.pi/2+o*3;c.set_line_cap(1);c.move_to(245,960);c.line_to(245+74*math.cos(a),960+74*math.sin(a));st(c,GO,16)
    c.restore()
    for i in range(9):
        u=(t-.65-i*.09)/.8
        if 0<u<1:bill(c,500+(i-4)*150*u,930-560*math.sin(u*2.4)*.45-60*u,.9,i+u*4,cl((1-u)*3))
    box(c,300,712,400,130,18,NI);tx(c,money(24000*(1-q)),500,814,96,PK if q>.98 else MI,al=.5)
    head(c,1,"FIN DU CHAPITRE 1 :","TON ARGENT DISPARAÎT",t,PA,VI)
    fix(c,"METS 5 000 $ EN ÉPARGNE","Et dépense le reste avant Tourist Trap",t,1.5)
def s2(c,t):
    f=int(t*7)%2;c.set_source_rgb(*PK);c.paint()
    c.save();c.rectangle(0,610,W,1310);c.clip();a0=t*3
    for s,k in((0,SK),(math.pi,PA)):
        a=a0+s;c.move_to(500,740);c.line_to(500+1800*math.cos(a),740+1800*math.sin(a));c.line_to(500+1800*math.cos(a+.5),740+1800*math.sin(a+.5));c.close_path();fl(c,k,.45)
    c.restore()
    box(c,390,745,220,36,8,NI);c.new_path();c.arc(500,745,85,math.pi,0);c.close_path();fl(c,SK if f else PA);ci(c,500,712,26,NI)
    for i in range(5):
        u=cl((t-.6-i*.13)/.55);x=330+i*85
        if u<1:bill(c,x+(i-2)*170*u,905-330*u*(1-u)*2-60*u,1.0,math.pi/2+(i-2)*.12+u*4,1-u**3)
    box(c,215,920,570,280,40,(.36,.20,.13));box(c,215,920,570,70,30,(.27,.14,.09));box(c,640,1010,175,100,40,(.27,.14,.09));ci(c,695,1060,24,GO)
    c.set_dash([22,16]);rr(c,238,1004,524,174,26);st(c,GO,5,.7);c.set_dash([])
    head(c,2,"MORT OU ARRÊTÉ ?","TON CASH EST PERDU",t,PA,PK)
    fix(c,"DÉPOSE-LE AU DISTRIBUTEUR","Dès que la mission Buck Me est faite",t,1.2)
def gun(c,x,y,s,k):
    c.save();c.translate(x,y);c.scale(s,s);box(c,-130,-70,260,62,10,k);box(c,-120,-20,215,34,8,k)
    c.move_to(-112,0);c.line_to(-30,0);c.line_to(-58,135);c.line_to(-140,135);c.close_path();fl(c,k)
    rr(c,-34,4,74,56,20);st(c,k,14);box(c,100,-88,18,22,4,k);c.restore()
def s3(c,t):
    c.set_source_rgb(*PA);c.paint()
    for i,(x,l,k,g) in enumerate([(70,"RAMASSÉE",PK,NI),(515,"ACHETÉE",GR,NI)]):
        z=bk((t-.12-i*.12)/.3)
        if z<=0:continue
        c.save();c.translate(x+207,915);c.scale(max(z,.01),max(z,.01));c.translate(-207,-315)
        box(c,0,0,415,610,36,k);box(c,22,110,371,350,24,PA)
        tx(c,l,207,86,72,PA,mw=360,al=.5)
        if i==0:
            p=cl((t-.9)/.4);c.push_group();gun(c,207,270+30*p,1.15,g);c.pop_group_to_source();c.paint_with_alpha(1-.75*p);cross(c,207,285,115,PK,(t-.75)/.35)
            if t>.9:tx(c,"PERDUE",207,560,100,PA,mw=360,al=.5)
        else:
            gun(c,207,270+5*math.sin(t*6),1.15,g)
            if t>1.15:tx(c,"RÉCUPÉRÉE",207,558,82,PA,mw=330,al=.5)
        c.restore()
    head(c,3,"TU MEURS AVEC","UNE ARME RAMASSÉE",t,NI,PA)
    fix(c,"ACHÈTE TES ARMES","Reprends-les à l'armurerie ou au coffre",t,1.4)
def s4(c,t):
    c.set_source_rgb(*DG);c.paint()
    p=(t*2.2)%1;box(c,70,650,860,130,26,PK);tx(c,"AUTO",110,752,88,PA);tx(c,"ÉCRASÉE À CHAQUE FOIS",330,744,60,PA,mw=440)
    c.save();c.translate(850,715);c.rotate(t*5);c.new_path();c.arc(0,0,36,0,4.9);st(c,PA,13);c.move_to(12,-54);c.line_to(12,-14);c.line_to(42,-34);c.close_path();c.restore();c.new_path()
    for i in range(15):
        x=70+(i%5)*175;y=812+(i//5)*138;u=(t-.75-i*.06)/.2;on=u>0
        z=1+.12*math.sin(cl(u)*math.pi)
        c.save();c.translate(x+80,y+62);c.scale(z,z)
        box(c,-78,-60,156,120,20,MI if on else (.05,.42,.31))
        if on:box(c,-42,-44,84,88,10,DG);box(c,-22,-44,44,30,4,MI);box(c,-28,4,56,40,4,PA)
        else:tx(c,str(i+1),0,26,66,(.10,.56,.42),al=.5)
        c.restore()
    head(c,4,"PAS DE SAUVEGARDE ?","MISSION PAS REJOUABLE",t,PA,DG)
    fix(c,"SAUVEGARDE À LA MAIN","Pause > Jeu : tu as 15 emplacements",t,1.3)
def end(c,t):
    c.set_source_rgb(*GO);c.paint();z=.94+.06*eo(t/.2)
    c.save();c.translate(500,700);c.scale(z,z);c.translate(-500,-700)
    tx(c,"TU AS FAIT",70,520,260,NI,mw=860);tx(c,"LAQUELLE ?",70,790,260,NI,mw=860);c.restore()
    for i,(l,k) in enumerate([("ARGENT",VI),("CASH",PK),("ARMES",NI),("SAUVEGARDE",DG)]):
        x=70+(i%2)*440;y=880+(i//2)*200+6*math.sin(t*8+i);box(c,x,y,420,176,34,k)
        tx(c,str(i+1),x+32,y+136,130,GO);tx(c,l,x+125,y+120,84,PA,mw=270)
    tx(c,"Dis-le en commentaire",500,1390,66,NI,"Poppins",mw=860,al=.5,b=True)
S=[hook,s1,s2,s3,s4,end];ST=[sum(D[:i]) for i in range(len(D)+1)];L=ST[-1]
def frame(T):
    i=max(j for j in range(len(S)) if ST[j]<=T+1e-6);t=T-ST[i]
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);S[i](c,t)
    if i<len(S)-1 and D[i]-t<.1: # balayage de transition
        box(c,0,0,W*(1-(D[i]-t)/.1),H,0,NI)
    return s
def audio(p):
    sr=44100;n=int(L*sr);a=np.zeros(n);R=np.random.default_rng(7)
    def add(at,x,g):
        i=int(at*sr)
        if i<n:x=x[:n-i];a[i:i+len(x)]+=x*g
    def tt(d):return np.arange(int(d*sr))/sr
    q=tt(.35);kick=np.sin(2*np.pi*(45*q+100*.04*(1-np.exp(-q/.04))))*np.exp(-q*8)
    q=tt(.16);sn=(R.normal(size=len(q))*.6+np.sin(2*np.pi*190*q))*np.exp(-q*26)
    q=tt(.04);ht=np.diff(R.normal(size=len(q)),prepend=0)*np.exp(-q*110)
    b=60/106;hz=lambda m:440*2**((m-69)/12)
    ch=[(38,[62,65,69,72]),(34,[58,62,65,69]),(41,[60,65,69,72]),(36,[60,64,67,70])]
    for k in range(int(L/b)+1):
        T=k*b;r,no=ch[(k//4)%4]
        if k%4 in(0,2):add(T,kick,.85)
        if k%4==1:add(T+b*.5,kick,.6)
        if k%2:add(T,sn,.3)
        for h in range(4):add(T+h*b/4+(b*.04 if h%2 else 0),ht,.16 if h%2==0 else .09)
        for h in(0,.5,.75):
            q=tt(.3);add(T+h*b,np.tanh(2*np.sin(2*np.pi*hz(r)*q)+.6*np.sin(4*np.pi*hz(r)*q))*np.exp(-q*6)*np.minimum(q*300,1),.3)
        for h in range(4):
            q=tt(.3);f=hz(no[(k+h*3)%4]+12);add(T+h*b/4,(np.sin(2*np.pi*f*q)+.35*np.sin(6*np.pi*f*q))*np.exp(-q*13),.075)
    for x in ST[1:-1]:
        q=tt(.25);add(x-.22,np.convolve(R.normal(size=len(q)),np.ones(10)/10,'same')*(q/.25)**2,.6)
    for i,x in enumerate([1.5,1.2,1.4,1.3]): # "ding" de la solution
        for j,f in enumerate((1318.5,1976)):
            q=tt(.6);add(ST[i+1]+x+.07*j,(np.sin(2*np.pi*f*q)+.4*np.sin(2*np.pi*f*2.76*q))*np.exp(-q*8),.2)
    a=np.tanh(a*1.05);a*=.8/abs(a).max();a[-2200:]*=np.linspace(1,0,2200)
    w=wave.open(p,'wb');w.setparams((1,2,sr,0,'NONE',''));w.writeframes((a*32767).astype('<i2').tobytes());w.close()
if sys.argv[1]=='s':
    im=[0,ST[1]+.9,ST[1]+2.6,ST[2]+.85,ST[2]+2.3,ST[3]+2.5,ST[4]+2.6,ST[5]+.8]
    sh=C.ImageSurface(C.FORMAT_RGB24,W*2,H);c=C.Context(sh);c.scale(.5,.5)
    for n,T in enumerate(im):c.set_source_surface(frame(T),(n%4)*W,(n//4)*H);c.paint()
    sh.write_to_png('v/s.png')
else:
    audio('v/a.wav')
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr0 -s {W}x{H} -r {F} -i - -i v/a.wav -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart 4-erreurs-gta6.mp4'.split(),stdin=subprocess.PIPE)
    for f in range(round(L*F)):p.stdin.write(bytes(frame(f/F).get_data()))
    p.stdin.close();sys.exit(p.wait())
