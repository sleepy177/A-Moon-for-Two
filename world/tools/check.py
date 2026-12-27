"""Keyboard smoke test and instrumented WebGL route screenshots."""
from terrain import OUT
from pathlib import Path
from playwright.sync_api import sync_playwright
from subprocess import check_output
doc=(OUT/'DawnGarden.html').read_text()
proof=OUT/'proof'
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
    page=b.new_page(viewport=dict(width=920,height=540))
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)[:200]))
    def snap(n):
        print(n,page.locator('aside').inner_text(),flush=True)
        page.screenshot(path=proof/(n+'.png'))
    page.set_content(doc)
    page.wait_for_function("document.querySelector('aside').innerText.includes('雪松')")
    snap('Play')
    page.keyboard.down('w')
    page.wait_for_function("!document.querySelector('aside').innerText.includes('17 m')")
    page.keyboard.up('w')
    print('after W',page.locator('aside').inner_text(),flush=True)
    page.keyboard.press('Tab')
    page.wait_for_function("document.querySelector('aside').innerText.includes('薄荷')")
    snap('Mint')
    page.close()
    # Replay route through move()/interact() while rendering just the checkpoints.
    route=Path('tools/route.cjs').read_text().split(chr(96))[1].replace('p.model={rotation:{}}','')
    route=route.replace('assert(bridge)','yield "Bridge";assert(bridge)').replace('assert(stars','yield "Lens";assert(stars').replace('go(p,...pt)\n  if(pt[1]===61','go(p,...pt)\n  if(pt[1]===77&&p.id===0)yield "Skyway"\n  if(pt[1]===61').replace('return {bridge','yield "Final";return {bridge')
    source=Path('game.js').read_text().replace('requestAnimationFrame(frame)','').replace(' let last=',"""
 const assert=(ok,msg)=>{if(!ok)throw Error(msg||'route')}
 const replay=(function*(){"""+route+"""})()
 window.advance=()=>{const name=replay.next().value; frame(performance.now());return name}
 let last=""")
    bundle=check_output(['esbuild','--bundle','--minify'],input=source.encode()).decode()
    page=b.new_page(viewport=dict(width=920,height=540))
    page.on('pageerror',lambda e:errors.append(str(e)[:200]))
    page.set_content(doc.rsplit('<script>',1)[0]+'<script>'+bundle+'</script>')
    page.wait_for_function('typeof window.advance==="function"')
    for i in range(4):
        name=page.evaluate('advance()')
        page.wait_for_timeout(600)
        snap(name)
    assert not errors,errors
