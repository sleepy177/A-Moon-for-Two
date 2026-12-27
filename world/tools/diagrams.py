import matplotlib.pyplot as p
import numpy as np
from PIL import Image
from terrain import OUT,paths
from matplotlib.font_manager import FontProperties
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc')
for i,(key,title) in enumerate(zip(['Dawn','Loch','Basalt','Spring'],['曦光花园 · 石灰岩高峰','雾湖 · 冰川谷','黑沙海岸 · 玄武岩阶地','热泉盆地 · 矿物池'])):
    g=(np.asarray(Image.open(OUT/f'ue/{key}Height.png'),float)-32768)/128
    fig,ax=p.subplots(figsize=(9,10),facecolor='#f7f4e8')
    extent=(-63.5,63.5,-47.375,111.375)
    im=ax.imshow(g,extent=extent,cmap='terrain',origin='lower')
    ax.contour(g,extent=extent,colors='black',linewidths=.4,alpha=.25,levels=18)
    fig.colorbar(im,ax=ax,shrink=.55,label='m')
    ax.set_title(f'0{i+1}   /   '+title,fontproperties=font,fontsize=19,pad=14)
    ax.set_xlabel('X  /  m')
    ax.set_ylabel('Y  /  m')
    if i==0:
        for j,pts in enumerate(paths+[[(-3,0),(3,0)]]):
            ax.plot(*zip(*pts),color='#173552' if j not in (3,4) else '#b64828',lw=2,ls='--' if j in (3,4,5) else '-')
        for x,y,t in [(-24,-32,'雪松'),(19,-30,'薄荷'),(0,0,'断桥'),(16,13,'石门'),(7,25,'西花圃'),(40,32,'东花圃'),(15,38,'露珠塔'),(11,51,'观星仪'),(21,61,'信使'),(30,77,'光桥'),(30,94,'登帆')]:
            ax.scatter(x,y,c='#ffda82',edgecolor='#263948',zorder=5)
            ax.annotate(t,(x,y),xytext=(6,3),textcoords='offset points',fontproperties=font,color='#122335',bbox=dict(fc='white',ec='none',alpha=.85))
    fig.savefig(OUT/f'art/{key}.png',dpi=150,bbox_inches='tight')
    p.close(fig)
