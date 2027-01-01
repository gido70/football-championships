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
        await pg.goto(f'http://localhost:8790/match-live.html?id={I["live"]}');await pg.wait_for_timeout(3500)
        await pg.screenshot(path='shots/lv_top.png')
        await pg.mouse.click(81,465);await pg.wait_for_timeout(1800)
        await pg.evaluate("document.getElementById('voteWrap').scrollIntoView({block:'start'})");await pg.evaluate('scrollBy(0,-90)');await pg.wait_for_timeout(400)
        await pg.screenshot(path='shots/lv_vote1.png')
        c=await pg.evaluate("(()=>{const e=document.querySelector('#voteWrap .vote-card');if(!e)return null;const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2,document.querySelectorAll('#voteWrap .vote-card').length]})()");print('card',c)
        if c:
            await pg.mouse.click(c[0],c[1]);await pg.wait_for_timeout(1500);await pg.screenshot(path='shots/lv_vote2.png')
        await pg.evaluate("document.querySelector('iframe').scrollIntoView({block:'center'})");await pg.wait_for_timeout(800);await pg.screenshot(path='shots/lv_stream.png')
        r=await pg.evaluate("(()=>{const r=document.querySelector('iframe').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()");print('iframe',r)
        # stream: look for stream button/frame
        s=await pg.evaluate("(()=>{const f=document.querySelector('iframe');const b=[...document.querySelectorAll('a,button')].find(x=>/البث/.test(x.textContent));return [f?f.src:null,b?b.outerHTML.slice(0,150):null]})()");print(s)
        print(errs[:4]);await b.close()
asyncio.run(main())
