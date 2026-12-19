from array import array
from pathlib import Path
import math
import wave

root = Path(__file__).parent

def read(name):
    with wave.open(str(root / name), "rb") as f:
        assert f.getnchannels() == 1 and f.getsampwidth() == 2
        rate = f.getframerate()
        data = array("h", f.readframes(f.getnframes()))
    return rate, [x / 32768 for x in data]

def write(name, rate, data):
    with wave.open(str(root / name), "wb") as f:
        f.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        f.writeframes(array("h", (round(max(-0.899, min(0.899, x))*32767) for x in data)).tobytes())

def rms(data):
    return math.sqrt(sum(x*x for x in data)/len(data))

def periodic_filter(data, coeff):
    b0,b1,b2,a1,a2 = coeff
    x1=x2=y1=y2=0.0
    out=[]
    for cycle in range(3):
        out=[]
        for x in data:
            y=b0*x+b1*x1+b2*x2-a1*y1-a2*y2
            x2,x1=x1,x
            y2,y1=y1,y
            out.append(y)
    return out

rate,data=read("jcb_high.wav")
# One-pole lowpass, warmed over the periodic source.
a=1-math.exp(-2*math.pi*1800/rate)
state=0.0
for cycle in range(3):
    out=[]
    for x in data:
        state += a*(x-state)
        out.append(state)
gain=min(10**(-19/20)/rms(out), 0.899/max(map(abs,out)))
write("jcb_work.wav",rate,[x*gain for x in out])

rate,data=read("jcb_mid.wav")
A=10**(-12/40)
w=2*math.pi*1100/rate
alpha=math.sin(w)/(2*3)
a0=1+alpha/A
coeff=((1+alpha*A)/a0,-2*math.cos(w)/a0,(1-alpha*A)/a0,-2*math.cos(w)/a0,(1-alpha/A)/a0)
out=periodic_filter(data,coeff)
write("jcb_mid_soft.wav",rate,out)
