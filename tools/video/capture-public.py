import asyncio,json
from playwright.async_api import async_playwright
I=json.load(open('ids.json'));T=I['T']
FAKE=("(()=>{const off=Date.parse('NOWX')-Date.now();const D=Date;class FD extends D{constructor(...a){if(a.length===0)super(D.now()+off);else super(...a)}static now(){return D.now()+off}};window.Date=FD;})()").replace('NOWX',I['now'])
FONT=open('/home/claude/qa/fonts_local.css').read() if False else None
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True,service_workers='block')
        await ctx.add_init_script(FAKE)
        pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:150]))
        async def h(route):
            u=route.request.url
            if ('supabase.min.js' in u) or ('supabase-js' in u): return await route.fulfill(path='/home/claude/vid2/stub_vid.js',content_type='application/javascript')
            if 'fonts.googleapis.com/css' in u: return await route.fulfill(path='/tmp/fnt/all.css',content_type='text/css')
            if '/__fonts/' in u:
                return await route.fulfill(path='/tmp/fnt/node_modules/@fontsource/'+u.split('/__fonts/')[1])
            if u.startswith('http://localhost'): return await route.continue_()
            await route.abort()
        await pg.route('**/*',h)
        base=f'http://localhost:8790/tournament.html?id={T}'
        for name,url,wait in [('home',base+'#home',3500),('matches',base+'#matches',2500),('standings',base+'#standings',2500),('stats',base+'#stats',2500),('teams',base+'#teams',2500),
                              ('live',f'http://localhost:8790/match-live.html?id={I["live"]}',3500),('team',f'http://localhost:8790/team.html?id={I["team"]}',3000)]:
            await pg.goto(url);await pg.wait_for_timeout(wait)
            await pg.screenshot(path=f'shots/{name}_vp.png')
            await pg.evaluate("[...document.querySelectorAll('body *')].forEach(e=>{const c=getComputedStyle(e);if(c.position==='fixed'&&e.getBoundingClientRect().top>500)e.style.visibility='hidden'})")
            await pg.screenshot(path=f'shots/{name}.png',full_page=True)
            h_=await pg.evaluate("document.documentElement.scrollHeight");print(name,h_)
        print(errs[:5]);await b.close()
asyncio.run(main())
