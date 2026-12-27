from playwright.sync_api import sync_playwright
import sys
U='http://127.0.0.1:8105/'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for n,w,h in(('d',1440,900),('m',390,844)):
        g=b.new_page(viewport={'width':w,'height':h}); er=[]; g.on('pageerror',lambda e:er.append(str(e))); g.on('console',lambda m:er.append(m.text) if m.type=='error' else None); g.goto(U)
        try: g.wait_for_selector('.story.ready',timeout=60000)
        except Exception: print('hero not ready',er)
        g.evaluate("document.documentElement.style.scrollBehavior='auto'"); L=g.evaluate("document.querySelector('#story').offsetHeight-innerHeight")
        for i,f in enumerate((0,.52,.95)): g.evaluate(f'scrollTo(0,{L*f})'); g.wait_for_timeout(9000); g.screenshot(path=f'/home/claude/work/sh-{n}{i}.png')
        print(n,er,g.evaluate('document.documentElement.scrollWidth')-w)
        g.evaluate("document.querySelector('#routine').scrollIntoView()"); g.wait_for_timeout(900); g.locator('#routine').screenshot(path=f'/home/claude/work/sh-{n}-r.png')
        for a in ('oily','dry','combination','sensitive'):
            for c in ('basics','spots','dull','dry','marks'):
                g.evaluate(f"document.querySelector('#skin-{a}').click();document.querySelector('#concern-{c}').click()")
                r=[]
                for tm in ('am','pm'): g.evaluate(f"document.querySelector('[data-time={tm}]').click()"); r.append(' / '.join(g.locator('#steps strong').all_inner_texts()))
                if n=='d': print(a,c,'|',r[0],'||',r[1],'|',g.inner_text('#r-total'))
        g.fill('#q','sunscreen'); print(g.inner_text('#shown')); g.fill('#q','zzz'); print(g.is_visible('#none')); g.click('#clear')
        g.select_option('#f-skin','sensitive'); g.click('[data-type=serum]'); print(g.inner_text('#shown'),g.locator('#grid h3').all_inner_texts()); g.click('[data-type=""]'); g.select_option('#f-skin','')
        for y in range(0,g.evaluate('document.documentElement.scrollHeight'),600): g.evaluate(f'scrollTo(0,{y})'); g.wait_for_timeout(80)
        g.locator('#shop').screenshot(path=f'/home/claude/work/sh-{n}-s.png'); g.locator('.fruit').screenshot(path=f'/home/claude/work/sh-{n}-f.png'); g.locator('.deliver').screenshot(path=f'/home/claude/work/sh-{n}-e.png'); g.locator('footer').screenshot(path=f'/home/claude/work/sh-{n}-g.png')
        g.click('#grid [data-view=anaar-serum]') if n=='d' else g.evaluate("document.querySelector('#grid [data-view=anaar-serum]').click()"); g.wait_for_timeout(500); g.screenshot(path=f'/home/claude/work/sh-{n}-v.png'); g.click('#v-add'); g.keyboard.press('Escape'); g.evaluate("document.querySelector('#r-add').click()"); g.wait_for_timeout(400); g.screenshot(path=f'/home/claude/work/sh-{n}-b.png')
        g.click('[data-go=form]'); g.click('#order .btn'); print(g.inner_text('#e-phone')); g.fill('#o-name','Test'); g.fill('#o-phone','0300 1234567'); g.fill('#o-city','Lahore'); g.fill('#o-address','Street 1, Gulberg'); g.click('#order .btn'); 
        if n=='d': print(g.inner_text('#msg'))
        for w2 in (320,768,1100): g.set_viewport_size({'width':w2,'height':800}); print(w2,g.evaluate('document.documentElement.scrollWidth')-w2,end=' ')
        print(er); g.close()
    b.close()
