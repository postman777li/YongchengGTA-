"""Procedural field ambience, mechanical loops and two original pentatonic themes.
No recordings sampled. Loops wrap at exact sample boundaries and leave space for footsteps."""
from geo import GAME
import numpy as np, math, random, subprocess, imageio_ffmpeg
from scipy import signal
AUDIO=GAME/'audio'
AUDIO.mkdir(parents=True,exist_ok=True)
S=32000
T=2*np.pi
rng=np.random.default_rng(330150)
random.seed(35084)
def clock(n):return np.arange(round(n*S))/S
def bandnoise(t,lo,hi,n=2):
    a=rng.normal(0.,1.,len(t))
    b=signal.sosfilt(signal.butter(n,[lo,hi],fs=S,output='sos',btype='bandpass'),a)
    return b/(np.std(b)+1e-8)
def freq(key):return 440.*2.**((key-69)/12.)
def duck(t,a=.007,b=.055):return np.minimum(1.,np.maximum(0.,t/a))*np.minimum(1.,(t[-1]-t)/b)
def echo(a,ds=(.096,.143,.257,.381,.471),lr=False):
    b=a.copy()
    for i,s in enumerate(ds):
        delay=int(S*s)
        if len(a)>delay:b[delay:]+=a[:-delay]*(.33*.718**i)*(.74 if lr and i%2 else 1.)
    return b
def add(dst,x,a,pan=0.,loop=False):
    i=int(S*x);l=len(dst)
    if dst.ndim==2:a=a[:,None]*np.array([[math.sqrt(.5-.5*pan),math.sqrt(.5+.5*pan)]])
    while i>=l and loop:i-=l
    if i<0:a=a[-i:];i=0
    n=min(l-i,len(a))
    if n>0:dst[i:i+n]+=a[:n]
    if n>0 and loop and len(a)>n:dst[:len(a)-n]+=a[n:]
def save(name,buffer,peak=.925):
    shaped=buffer/(np.max(np.abs(buffer))+.00001)*peak
    cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-y','-v','error','-nostdin','-f','f32le','-ar',str(S),'-ac','1' if shaped.ndim==1 else '2','-i','pipe:0','-c:a','libvorbis','-q:a','5',str(AUDIO/(name+'.ogg'))]
    subprocess.run(cmd,input=shaped.astype('<f4').tobytes(),check=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    print(name,len(buffer)/S,'s',round(20*np.log10(np.sqrt(np.mean(shaped**2))+.000001),2),'dB')
def note(key,d,mode='piano',gain=1.):
    t=clock(d);w=freq(key)
    if mode=='reed':
        breath=bandnoise(t,w*.75,w*2.67)*.022
        vib=(.017*np.sin(T*5.14*t)+.008*np.sin(T*5.9*t))*(1.-np.exp(-t*5))
        phase=T*w*t+vib*5.+.18*np.exp(-t*49.)
        a=.71*np.sin(phase)+.277*np.sin(phase*2+.13)+.044*np.sin(phase*3+.9)+breath
        a*=duck(t,.119,min(.35,d*.4))*(.89+.05*np.sin(T*4.32*t))
    elif mode=='pad':
        a=np.zeros_like(t)
        for f in [.997,1.001,1.003,2.002,3.01]:
            a+=np.sin(T*w*f*t+rng.uniform(0.,T))/(3.*f**2)
        a*=duck(t,.61,min(1.3,d*.37))
    else:
        zheng=mode=='pluck'
        a=.04*bandnoise(t,w*.8,w*5.5)*np.exp(-t*42.)
        for i,v in enumerate([1.,.27,.17,.11,.045,.029,.023] if not zheng else [1.,.47,.14,.282,.138,.109,.067,.041,.03]):
            k=i+1
            phase=T*w*k*t*(1.+.000111*k*k)
            if zheng:phase+=.356*k*np.exp(-28.*t)+.12*np.sin(T*4.1*t)
            harmonic=np.sin(phase)+.42*np.sin(phase*1.00175)
            a+=v*harmonic*np.exp(-t*(1.13 if zheng else .72)*k**.58)
        a*=duck(t,.005 if zheng else .011,min(.42,d*.29))
    return a*gain
def song(evening=False):
    # Eight bars per phrase, song generated at a fixed seed for regression recordings.
    b=.882352941 if evening else .769230769
    length=b*4*32
    music=np.zeros((round(length*S),2),np.float32)
    roots=[50,45,47,43,42,43,40,45] if not evening else [47,43,50,45,47,43,40,45]
    chords={50:[50,57,62,66,69,76],45:[45,52,57,62,64,71],47:[47,54,59,62,66,69],43:[43,50,55,59,62,69],42:[42,49,54,57,61,64],40:[40,47,52,55,59,62]}
    phrases=[
        [[69,71,74],[76,74],[71,69,66],[64,66,69],[71,69],[66,64,62],[64,66],[64]],
        [[66,69,71],[69,64],[66,62,59],[62,64],[66,69,71],[74,76,74],[71,66,64],[69]],
        [[74,76,78],[81,76],[78,76,74],[71,69],[71,74,71],[69,66,64],[66,69,74],[76]],
        [[74,69],[66,64,62],[59,62,66],[69,71],[66,71,69],[64,66,62],[59,64,66],[62]]]
    for i in range(32):
        phrase,bar=i//8,i%8
        start=i*4*b;root=roots[bar]
        c=chords[root]
        for j,key in enumerate(c[1:5]):
            add(music,start,note(key,b*6.1,'pad',.070+.014*j),random.uniform(-.7,.7),True)
        add(music,start,note(12+root-12,b*4.3,'piano',.314),-.09,True)
        if i%4!=3:
            add(music,start+b*2.57,note(root+7,b*2.4,'piano',.13),.14,True)
        patterns=[[1,3,4,2,3,4],[1,2,3,4,5,3],[2,4,3,2,4,3]]
        for j,beat in enumerate([0.,.5,1.,1.5,2.5,3.]):
            if random.random()<.106:continue
            k=patterns[(i+phrase)%3][j]
            key=c[k]
            gain=.115 if j in [0,2,5] else .071
            add(music,start+b*beat+random.uniform(.001,.055),note(key,b*2.6,'piano',gain),random.uniform(-.53,.42),True)
        notes=phrases[(phrase+1 if evening else phrase)%4][bar]
        pattern=[[.12,2.57],[.04,1.48,2.78],[.31,1.12,2.03]][min(2,len(notes)-1)]
        if len(notes)==1:pattern=[.063]
        for j,key in enumerate(notes):
            dur=min(3.71,(pattern[j+1] if j+1<len(notes) else 3.95)-pattern[j]+.07)*b
            if (i%16 in [0,1,2,3,6,7,12,13,14])!=evening:
                first=note(key,max(dur+.97,1.8),'pluck',.162)
            else:first=note(key,max(dur,.43),'reed',.196)
            add(music,start+b*pattern[j],first,.207,True)
        if phrase in (1,2) and i%2==0:
            for tt in [.0,2.15]:
                t=clock(.47)
                resp=.045*np.sin(T*(63*t-.4*np.exp(-12*t)))*np.exp(-t*10.)
                add(music,start+b*tt,resp*duck(t),-.14,True)
    out=music.copy()
    for i,(dt,mul) in enumerate([(.053,.123),(.14,.095),(b*.496,.125),(b*.746,.115),(1.13,.048),(1.33,.036)]):
        out+=np.roll(music[:,::-1] if i%2==0 else music,int(S*dt),axis=0)*mul
    save('nightfall' if evening else 'old_lane',np.tanh(out*1.25),.75)
def mechanical():
    for k in ['sedan','bike']:
        t=clock(3.)
        base=52 if k=='sedan' else 40
        wobble=.092*np.sin(T*t*2.)+.034*np.sin(T*t*6.)+.156*np.sin(T*t*1.)
        phase=T*base*t+wobble
        amps=[.59,.24,.22,.10,.067,.044,.061,.023,.022] if k=='sedan' else [.61,.37,.3,.11,.13,.12,.082,.078,.04,.05,.02]
        a=sum(u*np.sin(phase*(i+1)+rng.uniform(0.,T)) for i,u in enumerate(amps))
        a+=.31*np.sin(phase*.5)
        a+=.042*bandnoise(t,68,591)*(.83+.22*np.sin(phase))
        a+=.016*bandnoise(t,307,1461)
        a*=.941+.02*np.sin(T*3.*t)
        save(k+'_loop',np.tanh(a)*duck(t,.0009,.0009))
    for k,noise in [('tyre',(113,1125)),('rush',(179,2856))]:
        t=clock(6)
        a=bandnoise(t,*noise)+.3*bandnoise(t,65,239)
        save(k,a*duck(t,.016,.016))
    t=clock(.713)
    close=np.cos(T*92*t)*np.exp(-t*17)+bandnoise(t,46,501)*np.exp(-t*23.)
    hit=bandnoise(t,580,4109)*np.exp(-t*64.)
    save('open',echo((close+np.roll(hit,486)*.5+np.roll(close,1720)*.52)*duck(t,.002)))
    save('bump',echo((close+np.roll(close,932)*.41+bandnoise(t,182,994)*np.exp(-t*9.)*.63)*duck(t,.003)))
    save('switch',echo(hit*duck(t,.002)))
    save('start',echo((np.sin(T*(32.*t+t*t*12.))+.48*np.sin(T*93.*t)+bandnoise(t,161,1126)*.16)*duck(t,.055,.29)))
    save('horn',echo((.92*np.sin(T*398*t)+.83*np.sin(T*495*t)+.29*np.sin(T*796*t)+.22*np.sin(T*990*t))*np.exp(-np.maximum(0.,t-.271)*18.)*duck(t,.024)))
def actions():
    for key,d,hi in [('step',.34,2774),('grass',.421,4720),('jump',.38,1908),('land',.51,2513),('waterstep',.413,5312),('splash',.95,6209)]:
        for i in range(3):
            t=clock(d)
            if key in ('waterstep','splash'):
                a=bandnoise(t,340,hi)*np.exp(-t*5.3/d)
                for j in range(31):
                    f=rng.uniform(340.,2310.)
                    x=clock(.061)
                    tone=np.sin(T*(f*x+x*x*f*2.1))*np.exp(-x*38.)*duck(x,.003,.023)
                    add(a,rng.uniform(.02,d*.59),tone*rng.uniform(.08,.24))
                a*=duck(t,.018)
            else:
                t0=.066+rng.uniform(0,.044)
                heel=bandnoise(t,67,169)*np.exp(-t*26.)
                grit=bandnoise(t,880,hi)*np.exp(-t*(23 if key!='grass' else 15.))*rng.uniform(.164,.245)
                base=bandnoise(t,119,456)*np.exp(-t*36.)*.44
                a=(heel+base+grit)*duck(t,.005)
                a+=np.roll(a,int(t0*S))*.47
                if key=='grass':a+=grit*duck(t,.021)
            save(key+str(i),a*duck(t,.002))
    for name,seq in [('ding',[74,81]),('collect',[66,69,74,76,81]),('click',[78]),('save',[76,74]),('bell',[86,86]),('photo',[81,86])]:
        t=clock(1.6);a=np.zeros_like(t)
        for i,k in enumerate(seq):add(a,.105*i,note(k,.208 if name in ['click','photo'] else 1.19,'pluck',.37))
        if name=='photo':a+=.39*bandnoise(t,1272,7366)*np.exp(-t*29.)*duck(t,.003)
        save(name,echo(a),.71)
def field():
    for zone in ['city','stream','green','evening','stove']:
        t=clock(26.)
        a=np.zeros((len(t),2))
        for i in range(2):
            wide=bandnoise(t,104,335)*.115
            wide+=bandnoise(t,180,1590)*.07
            wide+=bandnoise(t,1270,6318)*.027
            swell=(.76+.12*np.sin(T*t*4/26.+i*.6)+.15*np.sin(T*t*7/26.))
            a[:,i]=wide*swell
            if zone=='stream':
                a[:,i]+=(.17*bandnoise(t,440,1869)+.089*bandnoise(t,1081,5189))*(.68+.184*np.sin(T*t*11/26.+i*.63)+.085*np.cos(T*t*19/26.))
            if zone=='stove':
                a[:,i]+=bandnoise(t,1270,10165)*.26
        if zone in ['city','green']:
            for j in range(16 if zone=='green' else 8):
                f=rng.uniform(1898.,3380.);k=rng.integers(1,6);start=rng.uniform(.2,23.);pan=rng.uniform(-.91,.91)
                for i in range(k):
                    s=clock(rng.uniform(.069,.19))
                    bend=rng.uniform(.11,.42)
                    y=np.sin(T*(s*f+.5*s*s*f*bend/.1)+1.6*np.sin(83*s))*duck(s,.022,.032)
                    add(a,start+.21*i,y*.092,pan)
        if zone=='city':
            for j in range(7):
                t0=rng.uniform(1.,23.)
                vel=rng.choice([-1.,1.])
                t1=t-t0
                move=np.arctan(t1*1.6)*vel
                vol=.19/np.sqrt(.645+t1*t1)
                hum=np.sin(T*91.*t1-13.*np.sqrt(.7+t1*t1))
                a+=np.column_stack((np.cos(move*.49+.77),np.sin(move*.49+.77)))*(vol*(bandnoise(t,366,1088)+.61*hum))[:,None]
        if zone=='evening':
            for j in range(33):
                s=clock(rng.uniform(.25,1.95));f=rng.uniform(3500.,4280.)
                chirp=(np.sin(T*f*s)+.17*np.sin(T*2*f*s))*(.5+.5*np.sin(T*33.*s))**3
                add(a,rng.uniform(.0,24.),chirp*.077*duck(s,.074,.161),rng.uniform(-.93,.93))
        if zone=='stove':
            for j in range(150):
                s=clock(.054)
                add(a,rng.uniform(.0,25.),bandnoise(s,2322,9472)*np.exp(-s*78.)*duck(s,.001,.005)*.42,rng.uniform(-.9,.9))
        save(zone,a*duck(t,.176,.184)[:,None])
def menu_foley():
    for name,start,end,length,decay in [('hover',550,390,.068,42.),('ui_enter',306,973,.18,15.),('ui_exit',427,144,.151,19.),('ui_error',107,71,.177,24.)]:
        t=clock(length)
        y=.65*np.sin(T*(start*t+(end-start)*t*t/(2.*length)))+.27*bandnoise(t,370,1840)
        save(name,(y*np.exp(-decay*t)+.17*bandnoise(t,110.,246.)*np.exp(-22*t))*duck(t,.002,.016))
def street_session():
    # A small original layer of Foley, title drizzle and pursuit percussion.
    t=clock(.252)
    save('swing',bandnoise(t,321,2252)*np.exp(-((t-.109)/.062)**2)*duck(t,.03,.061))
    t=clock(.346)
    thud=np.exp(-19*t)*(.81*np.sin(T*(76*t+1.18*np.exp(-t*73)))+.42*bandnoise(t,80,336))
    save('thud',(thud+.21*bandnoise(t,720,2401)*np.exp(-58*t))*duck(t,.003,.081))
    t=clock(.508)
    save('note_hit',echo((np.sin(T*587.33*t)+.41*np.sin(T*880*t)+.32*np.sin(T*1174.6*t))*np.exp(-8*t)*duck(t,.007,.087)))
    save('note_miss',(np.sin(T*128*t)+.42*np.sin(T*134*t))*np.exp(-10*t)*duck(t))
    t=clock(3.)
    bell=.41*np.sin(T*123.471*t+1.08*np.sin(T*1.332*t))+.13*np.sin(T*291*t)
    save('quiet_ev',(bell+bandnoise(t,320,951)*.076)*duck(t,.02,.021))
    clicks=np.zeros_like(t)
    for j in range(24):
        s=clock(.065)
        a=(bandnoise(s,1920,5200)+.48*np.sin(T*3210*s))*np.exp(-131.*s)*duck(s,.0006,.016)
        add(clicks,j*.125,a*rng.uniform(.67,1.))
    save('chain',clicks+bandnoise(t,100,1600)*.031)
    t=clock(14.)
    rain=np.column_stack([bandnoise(t,1650,11400,2)*.32+bandnoise(t,130,724,2)*.41 for i in range(2)])
    for j in range(476):
        s=clock(.068)
        wave=np.sin(T*(s*rng.uniform(260,1280)+s*s*rng.uniform(1100.,41000.)))*np.exp(-68.*s)
        a=(wave+.46*bandnoise(s,1810,7900)*np.exp(-94*s))*duck(s,.002,.023)
        add(rain,rng.uniform(.0,14.),a*rng.uniform(.43,1.22),rng.uniform(-1.,1.),True)
    save('rain_lane',rain*duck(t,.087,.087)[:,None])
    t=clock(16.)
    drums=np.zeros((len(t),2))
    for i in range(32):
        s=clock(.441)
        pulse=np.sin(T*(52*s+.82*np.exp(-s*39)))*np.exp(-9.4*s)*duck(s,.002,.031)
        add(drums,i*.5,pulse*.68)
        if i%2==1:add(drums,i*.5,bandnoise(s,1240,6500)*np.exp(-19*s)*duck(s,.003,.068)*.32,.16)
        s=clock(.194)
        for n in range(2):add(drums,i*.5+.23+n*.14,bandnoise(s,4412,10600)*np.exp(-71*s)*duck(s,.001,.056)*.18,.3 if n==0 else -.3,True)
        s=clock(.79)
        f=freq([38,38,40,43,41,43,45,38][i%8])
        a=np.sin(T*f*s+.76*np.sin(T*2*f*s))*.78+.19*np.cos(T*3*f*s)
        add(drums,i*.5+.246,a*duck(s,.052,.33)*.51,-.131,True)
    save('chase',drums)
if __name__=='__main__':
    mechanical()
    actions()
    field()
    song()
    song(True)
    street_session()
    menu_foley()

