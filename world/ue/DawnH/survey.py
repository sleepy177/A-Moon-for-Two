"""Actual compact WestV2 vertex elevations and one complete pair of recorded source routes."""
import sys,csv,json
import numpy as np
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.font_manager import FontProperties
macro,cache,trace,project,out=map(Path,sys.argv[1:])
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc')
world=np.load(macro/'WorldV52V2_ExactAboveDatumMacro_OFF.npz')
h=np.full(1009**2,np.nan)
h[world['source_vertex_flat_indices']]=world['world_vertices_km'][:,2]*1000
reg=json.loads((project/'ArtSource/WestV2/registration.json').read_bytes())
fig,(a,b)=plt.subplots(1,2,figsize=(16,9),width_ratios=[1.26,1],facecolor='#faf8ef')
a.set_facecolor('#c7dedf')
a.imshow(np.ma.masked_less(h.reshape(1009,1009),-86),extent=(-4,8196,8196,-4),cmap='terrain',vmin=-215,vmax=365)
for key in ('01','02','03','04A','05','06','07','08','09','10-natural'):
    x,y,_=reg['anchors'][key]
    a.text(x,y,key[:2],ha='center',va='center',color='white',bbox=dict(boxstyle='circle',fc='#213844',ec='white'))
a.set_title('WestV2   /   八岛十章候选地形与章节原点',fontproperties=font,fontsize=17,pad=14)
f=np.load(cache/'field.npz')['flags']
masked=np.zeros_like(f)
for i,flag in enumerate([64,8,4,16,2,1],1):masked[(f&flag)!=0]=i
b.imshow(masked,extent=(-52,52,-44,100),origin='lower',cmap=ListedColormap(
    ['#eef0d9','#9ebb87','#b5b29d','#75b9ce','#857859','#544736','#d3af74']))
rows=list(csv.DictReader(trace.open()))
for seat,color,title in [('0','#a54427','Cedar'),('1','#4d388c','Mint')]:
    path=np.array([(float(r['x'])/100,-float(r['y'])/100) for r in rows if r['seat']==seat and r['run']=='1'])
    b.plot(*path.T,lw=1.8,color=color,label=title,ls='--' if seat=='1' else '-')
for x,y,label in [(-24,-32,'西入口'),(19,-30,'东入口'),(0,0,'断桥'),(16,13,'月门'),(7,25,'花谷'),(15,38,'塔'),(11,49,'观星仪'),(21,61,'信使'),(30,85,'光桥'),(25,98,'帆台')]:
    b.annotate(label,(x,y),xytext=(-10,-3),textcoords='offset points',ha='right',fontproperties=font,
               bbox=dict(fc='white',ec='none',alpha=.85,pad=1.6))
b.legend(loc='upper left')
b.set_title('曦光花园   /   双席脚下采样 · 第 1 组',fontproperties=font,fontsize=17,pad=14)
for ax in (a,b):
    ax.set_xlabel('East  /  m')
    ax.tick_params(colors='#54656a')
    for sp in ax.spines.values():sp.set_visible(False)
a.set_ylabel('South  /  m')
b.set_ylabel('North  /  m')
fig.text(.5,.035,'工程测绘图    ·    宏观图保留局部切片空位    ·    路线为离线采样    ·    跨章航行与 UE 实机尚未验证',fontproperties=font,ha='center',fontsize=12)
fig.subplots_adjust(left=.065,right=.97,bottom=.13,top=.90,wspace=.13)
fig.savefig(out,dpi=145)
