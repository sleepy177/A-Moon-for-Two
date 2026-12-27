from terrain import OUT
import gzip,base64
from pathlib import Path
game=OUT/'game'
with (OUT/'DawnGarden.html').open('w') as f:
    f.write("""<!doctype html><meta charset=utf-8><title>曦光花园 · A Moon for Two</title>
<style>body{margin:0;background:#142632;color:#fff6d7;font:16px system-ui;overflow:hidden}aside,footer{position:absolute;left:3%;padding:14px 22px;background:#102433dd;border-left:3px solid #dbbd80;line-height:1.7}aside{top:5%}footer{bottom:5%;font-size:14px}b{color:#f7cc7b;letter-spacing:3px}</style>
<aside>正在载入曦光花园…</aside><footer>WASD 移动　空格 跳跃　E 操作　Tab 切换旅人　·　方向键 / 回车可同时控制另一人</footer><script>const terrain=""")
    f.write((game/'terrain.json').read_text()+';const obstacles='+(game/'collision.json').read_text()+';const files=[')
    for n in ['garden','Cedar','Mint']:
        f.write('"'+base64.b64encode(gzip.compress((game/(n+'.glb')).read_bytes(),3,mtime=0)).decode()+'",')
    f.write('];</script><script>'+(game/'bundle.js').read_text()+'</script>')
