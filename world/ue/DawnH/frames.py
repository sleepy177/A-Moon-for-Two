"""Summarize UE CSV profiler FrameTime in milliseconds, without removing hitches."""
import csv, sys, math, json
def summarize(rows):
    header=next(rows)
    index=[k.strip().lower() for k in header].index('frametime')
    values=[]
    for row in rows:
        if not row or row[0].startswith('[Metadata]') or row==header:continue
        ms=float(row[index])
        if not math.isfinite(ms) or ms<=0:raise ValueError('Invalid frame duration')
        values.append(ms)
    if len(values)<600:raise ValueError('Need at least 600 consecutive frames')
    values.sort()
    return dict(frames=len(values),fps=len(values)*1000/sum(values),
                over_budget=sum(ms>1000/60 for ms in values),
                **{f'p{p}_ms':values[math.ceil(p*.01*len(values))-1] for p in (50,95,99)})
if __name__=='__main__':
    with open(sys.argv[1],encoding='utf-8-sig',newline='') as stream:
        print(json.dumps(summarize(csv.reader(stream)),indent=2))
