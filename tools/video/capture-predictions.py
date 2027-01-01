import asyncio,json
from playwright.async_api import async_playwright
exec(open('cap4.py').read().split('async def main')[0])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True,service_workers='block')
        await ctx.add_init_script(FAKE);pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:150]));pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        async def h(route):
            u=route.request.url
            if ('supabase.min.js' in u) or ('supabase-js' in u): return await route.fulfill(path='/home/claude/vid2/stub_vid.js',content_type='application/javascript')
            if 'fonts.googleapis.com/css' in u: return await route.fulfill(path='/tmp/fnt/all.css',content_type='text/css')
            if '/__fonts/' in u: return await route.fulfill(path='/tmp/fnt/node_modules/@fontsource/'+u.split('/__fonts/')[1])
            if 'youtube' in u and '/embed/' in u: return await route.fulfill(path='/home/claude/vid2/build/yt.html',content_type='text/html')
            if u.startswith('http://localhost'): return await route.continue_()
            await route.abort()
        await pg.route('**/*',h)
        await pg.goto(f'http://localhost:8790/predictions.html?tid={T}');await pg.wait_for_timeout(3000)
        info=await pg.evaluate("""(()=>{const ins=[...document.querySelectorAll('input[type=number],input[inputmode=numeric]')].filter(i=>!i.disabled);if(!ins.length)return null;const card=ins[0].closest('article,.card,.fx,.fixture,div[class*=fix]')||ins[0].parentElement.parentElement.parentElement;card.id='pickcard';ins[0].id='in1';ins[1].id='in2';const btn=[...card.querySelectorAll('button')].find(b=>!b.disabled);if(btn)btn.id='sendbtn';card.scrollIntoView({block:'center'});const r=card.getBoundingClientRect();return {cls:card.className,btn:btn&&btn.textContent.trim(),top:r.top}})()""")
        print(info);await pg.wait_for_timeout(500)
        await pg.screenshot(path='shots/pr_1.png')
        r1=await pg.evaluate("(()=>{const a=document.getElementById('in1').getBoundingClientRect(),b=document.getElementById('in2').getBoundingClientRect(),c=document.getElementById('sendbtn').getBoundingClientRect();return [a.x+a.width/2,a.y+a.height/2,b.x+b.width/2,b.y+b.height/2,c.x+c.width/2,c.y+c.height/2]})()")
        print('coords',[round(x) for x in r1])
        await pg.fill('#in1','2');await pg.fill('#in2','1');await pg.wait_for_timeout(300);await pg.screenshot(path='shots/pr_2.png')
        await pg.click('#sendbtn');await pg.wait_for_timeout(1500);await pg.screenshot(path='shots/pr_3.png')
        for t in ['مساري','الترتيب']:
            try:
                await pg.click(f'button:has-text("{t}")');await pg.wait_for_timeout(1500);await pg.evaluate('scrollTo(0,0)');await pg.wait_for_timeout(300);await pg.screenshot(path=f'shots/pr_{t}.png',full_page=True)
            except Exception as e: print('tab',t,e)
        print(errs[:4]);await b.close()
asyncio.run(main())
