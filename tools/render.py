import sys,base64,io,time
from playwright.sync_api import sync_playwright
from PIL import Image
only=sys.argv[1:]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(); g.on('pageerror',lambda e:print('ERR',e)); g.on('console',lambda m:print(m.text) if m.type=='error' else None); g.goto('http://127.0.0.1:8105/tools/render.html'); g.wait_for_function('window.ready',timeout=90000)
    for i in (only or g.evaluate('ids')):
        im=Image.open(io.BytesIO(base64.b64decode(g.evaluate('i=>shoot(i)',i).split(',')[1]))).resize((600,720),Image.LANCZOS); im.save(f'img/{i}.webp',quality=84,method=6)
    b.close()
