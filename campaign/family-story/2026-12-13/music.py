import numpy as np, wave, sys
sr=44100; dur=float(sys.argv[2]); out=sys.argv[1]
t_total=int(sr*dur); y=np.zeros(t_total+sr*5)
def note(f,start,length=1.6,amp=0.22):
    n=int(sr*length); t=np.arange(n)/sr
    env=np.exp(-t*3.2)*(1-np.exp(-t*400))
    s=(np.sin(2*np.pi*f*t)+0.35*np.sin(2*np.pi*2*f*t)*np.exp(-t*5)+0.12*np.sin(2*np.pi*3.01*f*t)*np.exp(-t*8))*env*amp
    i=int(start*sr); y[i:i+n]+=s
A=lambda m:440*2**((m-69)/12)
# gentle original progression: C - Am - F - G, arpeggiated eighths at 84bpm
beat=60/84/2
chords=[[60,64,67,72],[57,60,64,69],[53,57,60,65],[55,59,62,67]]
mel=[76,74,72,74, 72,71,69,71, 69,72,77,76, 74,72,71,74]
tt=0;k=0
while tt<dur:
    ch=chords[(k//8)%4]
    note(A(ch[[0,1,2,3,2,1,2,1][k%8]]),tt,amp=0.13)
    if k%2==0: note(A(mel[(k//2)%16]),tt,length=2.2,amp=0.16)
    if k%8==0: note(A(ch[0]-12),tt,length=3,amp=0.12)
    tt+=beat;k+=1
# simple echo
d=int(sr*0.27); y[d:]+=0.3*y[:-d]
y=y[:t_total]; fade=int(sr*1.2); y[-fade:]*=np.linspace(1,0,fade); y[:int(sr*0.05)]*=np.linspace(0,1,int(sr*0.05))
y=y/np.max(np.abs(y))*0.6
w=wave.open(out,'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y*32767).astype(np.int16).tobytes()); w.close()
