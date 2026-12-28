"""Mechanical effects for the hand-cranked message spool, one synthetic mono PCM sound effect."""
from pathlib import Path
import math
import random
import wave
import array
import sys

rate=48000
rng=random.Random(9317)
samples=[0.]*(rate*3)
def knock(start, level, resonance, decay):
    for i in range(min(int(decay*rate*7), len(samples)-int(start*rate))):
        t=i/rate
        hit=rng.uniform(-1,1)*math.exp(-1400*t)
        metal=math.sin(math.tau*resonance*t)+.31*math.sin(math.tau*resonance*2.73*t)
        samples[int(start*rate)+i]+=level*(hit+.62*metal*math.exp(-t/decay))

knock(.02,1,340,.044)
knock(.106,.45,540,.027)
start=.13
while start<2.54:
    speed=min(1,(start-.12)*2.8,(2.68-start)*2.4)
    knock(start,rng.uniform(.14,.28),rng.uniform(766,862),.007)
    start+=.033/(speed+.12)+rng.uniform(-.002,.002)
knock(2.59,.50,390,.04)
knock(2.667,.32,270,.045)
low=0.
for i in range(len(samples)):
    t=i/rate
    low=.77*low+.23*rng.uniform(-1,1)
    samples[i]+=.16*low*max(0,min(1,(t-.08)*5,(2.64-t)*4))
peak=max(map(abs,samples))
pcm=array.array('h',(round(25400*x/peak) for x in samples))
if sys.byteorder!='little':
    pcm.byteswap()
with wave.open(str(Path(__file__).parent/'SourceArt/Audio/RelayTransport.wav'),'wb') as stream:
    stream.setparams((1,2,rate,0,'NONE','NONE'))
    stream.writeframes(pcm.tobytes())
