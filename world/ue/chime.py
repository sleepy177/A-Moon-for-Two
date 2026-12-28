"""Single struck bronze wind chime for the flower beds. Mono 48 kHz PCM."""
import array
import math
from pathlib import Path
import random
import sys
import wave

rate = 48000
randomness = random.Random(49)
# Decaying approximation of inharmonic flexural modes after one clapper impact.
modes = ((748, .55, .65), (751.6, .27, .6), (1914, .19, .41),
         (3451, .11, .24), (4803, .07, .14), (7281, .035, .09))
samples = []
for frame in range(rate * 3):
    t = frame / rate
    resonance = sum(amplitude * math.exp(-t/decay) * math.sin(math.tau*frequency*t)
                    for frequency,amplitude,decay in modes)
    strike = .15 * randomness.uniform(-1,1) * math.exp(-t/.004)
    envelope = min(1, t/.002) * min(1, (3-t)/.12)
    samples.append((resonance+strike)*envelope)
peak = max(map(abs,samples))
pcm = array.array('h', (round(23500*s/peak) for s in samples))
if sys.byteorder!='little':
    pcm.byteswap()
with wave.open(str(Path(__file__).parent/'SourceArt/Audio/GardenChime.wav'),'wb') as output:
    output.setparams((1,2,rate,0,'NONE','NONE'))
    output.writeframes(pcm.tobytes())
