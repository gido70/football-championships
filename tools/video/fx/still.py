import asyncio,sys
from playwright.async_api import async_playwright
m=sys.argv[1];ts=[float(x) for x in sys.argv[2].split(',')]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
        pg=await b.new_page(viewport={'width':1920,'height':1080});e=[];pg.on('pageerror',lambda x:e.append(str(x)))
        await pg.goto(f'file:///home/claude/fx/fx.html?m={m}');await pg.evaluate('document.fonts.load("700 64px Ami")');await pg.evaluate('document.fonts.load("700 34px Alx")');await pg.wait_for_timeout(500)
        for t in ts: await pg.evaluate(f'render({t})');await pg.screenshot(path=f'/tmp/fx_{m}_{t}.jpg',type='jpeg',quality=85)
        print(e);await b.close()
asyncio.run(main())
