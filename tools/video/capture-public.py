import asyncio,json
from playwright.async_api import async_playwright
exec(open('cap4.py').read().split('async def main')[0])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True,service_workers='block')
        await ctx.add_init_script(FAKE);pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:150]))
        async def h(route):
            u=route.request.url
            if ('supabase.min.js' in u) or ('supabase-js' in u): return await route.fulfill(path='/home/claude/vid2/stub_vid.js',content_type='application/javascript')
            if 'fonts.googleapis.com/css' in u: return await route.fulfill(path='/tmp/fnt/all.css',content_type='text/css')
            if '/__fonts/' in u: return await route.fulfill(path='/tmp/fnt/node_modules/@fontsource/'+u.split('/__fonts/')[1])
            if 'youtube' in u and '/embed/' in u: return await route.fulfill(path='/home/claude/vid2/build/yt.html',content_type='text/html')
            if u.startswith('http://localhost'): return await route.continue_()
            await route.abort()
        await pg.route('**/*',h)
        R={}
        async def rect(sel):
            return await pg.evaluate("s=>{const e=document.querySelector(s);if(!e)return null;const r=e.getBoundingClientRect();return [Math.round(r.x),Math.round(r.y+scrollY),Math.round(r.width),Math.round(r.height)]}",sel)
        async def hide(): await pg.evaluate("[...document.querySelectorAll('body *')].forEach(e=>{const c=getComputedStyle(e);if(c.position==='fixed'&&e.getBoundingClientRect().top>500)e.style.visibility='hidden'})")
        base=f'http://localhost:8790/tournament.html?id={T}'
        await pg.goto(base+'#home');await pg.wait_for_timeout(3500)
        R['home']={k:await rect(s) for k,s in {'ps':'#psEntry','install':'#installBtn','live':'.live-card,.hero-live,[class*=live]','details':'a[href*="match-live"]'}.items()}
        await pg.screenshot(path='shots/home_vp.png');await hide();await pg.screenshot(path='shots/home.png',full_page=True)
        await pg.goto(base+'#teams');await pg.wait_for_timeout(2500)
        R['teams']={'first':await rect('a[href*="team.html"]')};await hide();await pg.screenshot(path='shots/teams.png',full_page=True)
        await pg.goto(f'http://localhost:8790/team.html?id={I["team"]}');await pg.wait_for_timeout(3000)
        R['team']={'player':await rect('a[href*="player.html"]')};await pg.screenshot(path='shots/team.png',full_page=True)
        href=await pg.evaluate("(document.querySelector('a[href*=\"player.html\"]')||{}).href");print('player href',href)
        if href: await pg.goto(href);await pg.wait_for_timeout(3000);await pg.screenshot(path='shots/player.png',full_page=True);R['player_h']=await pg.evaluate('document.documentElement.scrollHeight')
        await pg.goto(f'http://localhost:8790/playstation.html?tid={T}&scope_tid={T}');await pg.wait_for_timeout(3000)
        R['ps']={'live':await rect('[class*=live]'),'h':await pg.evaluate('document.documentElement.scrollHeight')};await pg.screenshot(path='shots/ps.png',full_page=True)
        await pg.goto(f'http://localhost:8790/match-live.html?id={I["live"]}');await pg.wait_for_timeout(3500)
        R['live']={'iframe':await rect('iframe'),'vote':await rect('#voteWrap'),'h':await pg.evaluate('document.documentElement.scrollHeight')};await pg.screenshot(path='shots/live.png',full_page=True)
        json.dump(R,open('rects.json','w'));print(json.dumps(R));print(errs[:4]);await b.close()
asyncio.run(main())
