import asyncio,sys,os,shutil
from playwright.async_api import async_playwright
m=sys.argv[1];L=float(sys.argv[2]);d=f'/tmp/fxf_{m}';shutil.rmtree(d,ignore_errors=True);os.makedirs(d)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
        pg=await b.new_page(viewport={'width':1920,'height':1080})
        await pg.goto(f'file:///home/claude/fx/fx.html?m={m}');await pg.evaluate('document.fonts.load("700 76px Ami")');await pg.evaluate('document.fonts.load("700 34px Alx")');await pg.wait_for_timeout(500)
        for i in range(int(L*30)): await pg.evaluate(f'render({i/30})');await pg.screenshot(path=f'{d}/{i:04d}.jpg',type='jpeg',quality=93)
        await b.close()
asyncio.run(main())
