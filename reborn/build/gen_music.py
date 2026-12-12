import numpy as np, subprocess, os
SR=32000
def adsr(n,a,d,s,r):
    ai=min(int(a*SR),n); di=min(int(d*SR),max(0,n-ai)); ri=min(int(r*SR),max(0,n-ai-di))
    si=max(0,n-ai-di-ri); env=np.empty(n); idx=0
    if ai>0: env[:ai]=np.linspace(0,1,ai); idx=ai
    if di>0: env[idx:idx+di]=np.linspace(1,s,di); idx+=di
    if si>0: env[idx:idx+si]=s; idx+=si
    if ri>0: env[idx:idx+ri]=np.linspace(s,0,ri); idx+=ri
    if idx<n: env[idx:]=0
    return env
def note(freq,dur,amp=0.3,harm=(1,0.5,0.25,0.12),a=0.03,d=0.1,s=0.6,r=0.3,wobble=0.0):
    n=int(dur*SR); t=np.arange(n)/SR; sig=np.zeros(n)
    vib=1+wobble*np.sin(2*np.pi*5*t)
    for i,h in enumerate(harm):
        sig+=h*np.sin(2*np.pi*freq*(i+1)*t*vib)
    sig*=adsr(n,a,d,s,r)*amp
    return sig
def place(buf,sig,at):
    i=int(at*SR); j=min(len(buf),i+len(sig)); buf[i:j]+=sig[:j-i]

SA=130.81
BHAIRAV=[1,16/15,5/4,4/3,3/2,8/5,15/8,2]
YAMAN=[1,9/8,5/4,45/32,3/2,5/3,15/8,2]

def drone(T,scale_fifth=3/2,amp=0.14):
    n=int(T*SR); t=np.arange(n)/SR; buf=np.zeros(n)
    trem=1+0.06*np.sin(2*np.pi*0.08*t)
    for f,a in [(SA/2,0.5),(SA,0.42),(SA*scale_fifth,0.3),(SA*2,0.16)]:
        det=1+0.0015*np.sin(2*np.pi*0.05*t)
        buf+=a*np.sin(2*np.pi*f*det*t)
    buf*=trem*amp
    # soft tanpura plucks on Sa and Pa
    pl=0.0
    while pl<T-2:
        place(buf,note(SA,1.6,amp=0.05,harm=(1,0.6,0.4,0.3,0.2),a=0.005,d=0.3,s=0.3,r=1.0),pl)
        place(buf,note(SA*scale_fifth,1.6,amp=0.04,harm=(1,0.6,0.4,0.3),a=0.005,d=0.3,s=0.3,r=1.0),pl+0.8)
        pl+=1.6
    return buf

def melody(T,scale,motif,base=2,amp=0.22,wave=(1,0.5,0.25,0.12),rel=0.4,wob=0.0):
    n=int(T*SR); buf=np.zeros(n); tcur=0.0; k=0
    while tcur<T-1.0:
        deg,dur=motif[k%len(motif)]; k+=1
        if deg is None:
            tcur+=dur; continue
        oc=base+ (deg//len(scale)); d2=deg%len(scale)
        f=SA*scale[d2]*(2**(oc-1))
        place(buf,note(f,dur*0.95,amp=amp,harm=wave,a=0.04,d=0.15,s=0.55,r=rel,wobble=wob),tcur)
        tcur+=dur
    return buf

def perc_fury(T):
    n=int(T*SR); buf=np.zeros(n); t=0.0; step=0.26
    while t<T-step:
        # dha: low pitched blip
        dn=int(0.2*SR); tt=np.arange(dn)/SR
        f=90*np.exp(-tt*12)+46
        k=np.sin(2*np.pi*f*tt)*np.exp(-tt*9)*0.6
        place(buf,k,t)
        # tin offbeat
        if int(t/step)%2==1:
            tn=int(0.06*SR); nz=(np.random.rand(tn)*2-1)*np.exp(-np.arange(tn)/tn*6)*0.18
            place(buf,nz,t+step*0.5)
        t+=step
    return buf

def render(name,T,buf):
    buf=buf/(np.max(np.abs(buf))+1e-6)*0.92
    # gentle fade at head/tail for clean loop
    f=int(0.04*SR); buf[:f]*=np.linspace(0,1,f); buf[-f:]*=np.linspace(1,0,f)
    wav=(buf*32767).astype(np.int16)
    import wave as W
    p=f"audio/{name}.wav"; w=W.open(p,'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(wav.tobytes()); w.close()
    mp3=f"audio/{name}.mp3"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",p,"-codec:a","libmp3lame","-b:a","96k","-ar","32000","-ac","1",mp3],check=True)
    os.remove(p)
    print(name, round(T,1),"s ->", os.path.getsize(mp3)//1024,"KB")

# LAMENT (Bhairav) — slow, sombre
m=[(0,2.2),(1,1.6),(0,2.0),(None,0.6),(2,1.8),(1,1.4),(0,2.6),(None,1.0),(4,2.0),(3,1.6),(2,2.2),(1,1.6),(0,3.0),(None,1.2)]
T=32; buf=drone(T)+melody(T,BHAIRAV,m,base=2,amp=0.2,rel=0.9,wob=0.01); render("lament",T,buf)

# SUSPENSE — sparse, tense, high thin notes + low pulse
m=[(7,1.4),(None,2.0),(6,1.2),(None,2.6),(4,1.0),(None,3.0),(7,1.6),(None,2.4),(5,1.2),(None,3.2)]
T=28; buf=drone(T,amp=0.11)+melody(T,BHAIRAV,m,base=3,amp=0.12,rel=1.2,wave=(1,0.3,0.1))
# low heartbeat
t=0.0
while t<T-1:
    dn=int(0.18*SR); tt=np.arange(dn)/SR; k=np.sin(2*np.pi*(60*np.exp(-tt*10)+40)*tt)*np.exp(-tt*8)*0.25
    place(buf,k,t); place(buf,k*0.7,t+0.32); t+=1.5
render("suspense",T,buf)

# FURY (Bhairav, low, fast) + percussion
m=[(0,0.42),(2,0.42),(3,0.42),(4,0.42),(3,0.42),(2,0.42),(4,0.84),(5,0.42),(4,0.42),(3,0.42),(0,0.84),(None,0.42)]
T=24; buf=drone(T,amp=0.16)+melody(T,BHAIRAV,m,base=1,amp=0.26,rel=0.25,wave=(1,0.7,0.5,0.3))+perc_fury(T)
render("fury",T,buf)

# VEIL — quiet wandering, uneasy
m=[(0,1.8),(1,1.6),(3,2.0),(None,1.2),(1,1.6),(0,2.2),(None,1.6),(3,1.8),(1,2.0),(None,2.0)]
T=28; buf=drone(T,amp=0.10)+melody(T,[1,16/15,4/3,8/5,2],m,base=3,amp=0.12,rel=1.3,wave=(1,0.4,0.15),wob=0.015); render("veil",T,buf)

# RIVER (Yaman) — flowing, bright, water-like runs
def river_mel(T):
    n=int(T*SR); buf=np.zeros(n); tcur=0.0
    while tcur<T-1.2:
        start=np.random.randint(0,3); length=np.random.choice([3,4,5])
        for k in range(length):
            deg=start+k; oc=2+deg//len(YAMAN); f=SA*YAMAN[deg%len(YAMAN)]*(2**(oc-1))
            place(buf,note(f,0.5,amp=0.16,harm=(1,0.5,0.25),a=0.02,d=0.1,s=0.4,r=0.5),tcur+k*0.16)
        tcur+=length*0.16+np.random.choice([0.4,0.8])
    return buf
T=30; buf=drone(T,amp=0.12)+river_mel(T); render("river",T,buf)
