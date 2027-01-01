import numpy as np,wave,sys
SR=48000
def env(n,a,d):
    e=np.ones(n);ai=int(a*SR);e[:ai]=np.linspace(0,1,ai) if ai else 1;di=int(d*SR);e[-di:]*=np.linspace(1,0,di);return e
def noise(n,seed=0): return np.random.default_rng(seed).standard_normal(n)
def lp(x,a): # one-pole lowpass with coefficient array or scalar
    y=np.zeros_like(x);acc=0.0;a=np.broadcast_to(a,x.shape)
    for i in range(len(x)): acc+=a[i]*(x[i]-acc);y[i]=acc
    return y
def reverb(x,mix=.3):
    out=np.zeros(len(x)+SR*2);out[:len(x)]=x
    for d,g in ((1557,.78),(1617,.77),(1491,.79),(1422,.8),(1277,.82),(1356,.81)):
        y=np.zeros_like(out);buf=out.copy()
        for k in range(d,len(out),d): y[k:]+=0
        # simple feedback comb via convolution with decaying impulse train
        imp=np.zeros(int(SR*1.8));idx=np.arange(0,len(imp),d);imp[idx]=g**(np.arange(len(idx)))
        y=np.convolve(out,imp)[:len(out)];out_c=y
        if 'acc' not in dir(): acc=out_c/6
        else: acc+=out_c/6
    return (1-mix)*out+mix*acc/ (np.abs(acc).max()+1e-9)*np.abs(out).max()
def tone(f,dur,amp,a=.01,d=.5,kind='sin'):
    n=int(dur*SR);t=np.arange(n)/SR
    if kind=='sin': w=np.sin(2*np.pi*f*t)
    elif kind=='bell': w=np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*3)+.25*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*6);w*=np.exp(-t*1.6)
    elif kind=='pad': w=sum(np.sin(2*np.pi*f*(1+dt)*t) for dt in (-.004,0,.004))/3
    return w*env(n,a,d)*amp
def place(buf,x,t): i=int(t*SR);buf[i:i+len(x)]+=x[:max(0,len(buf)-i)]
def whoosh(dur,amp,f0,f1,seed):
    n=int(dur*SR);x=noise(n,seed);fc=np.geomspace(f0,f1,n);a=1-np.exp(-2*np.pi*fc/SR);y=lp(x,a)-lp(x,a*.3)
    e=np.sin(np.linspace(0,np.pi,n))**2;return y*e*amp
def boom(amp):
    n=int(2.2*SR);t=np.arange(n)/SR;f=45+70*np.exp(-t*9);ph=2*np.pi*np.cumsum(f)/SR
    return (np.sin(ph)*np.exp(-t*2.2)+.6*noise(n,5)*np.exp(-t*18))*amp
mode=sys.argv[1];L=7.0 if mode=='intro' else 6.0
N=int(L*SR);B=np.zeros(N)
if mode=='intro':
    place(B,tone(55,6.5,.18,a=1.2,d=2,kind='pad')+tone(82.4,6.5,.10,a=1.2,d=2,kind='pad'),0)
    place(B,whoosh(2.2,.9,200,6000,1),0.3)          # riser with the comet
    place(B,whoosh(0.7,1.0,3000,300,2),1.85)        # pass-by
    place(B,boom(1.0),2.45)                         # impact
    place(B,whoosh(1.0,.5,8000,1500,3),2.45)        # sparkle burst
    for k,f in enumerate((415.3,523.3,622.3,830.6,1046.5)): place(B,tone(f,3.5,.16,a=.005,d=2,kind='bell'),2.6+k*.09)
    for f in (207.65,261.6,311.1,415.3): place(B,tone(f,4.4,.09,a=.6,d=2.2,kind='pad'),2.6)
    place(B,tone(1661,1.6,.06,kind='bell'),3.8)    # sheen glint
else:
    for f in (207.65,261.6,311.1,415.3,523.3): place(B,tone(f,5.8,.08,a=1.0,d=2.5,kind='pad'),0)
    place(B,whoosh(3.2,.55,400,4000,4),0.3)
    for k,f in enumerate((830.6,1046.5,1244.5,1661)): place(B,tone(f,3,.11,kind='bell'),1.0+k*.22)
    place(B,tone(2093,2.5,.06,kind='bell'),4.3)
    B*=env(N,.01,1.6)
B=reverb(B,.28)[:N];B/=np.abs(B).max()/0.89
st=np.stack([B,np.roll(B,240)],1);st=(st*32767).astype(np.int16)
w=wave.open(f'{mode}.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(st.tobytes());w.close();print('ok',mode)
