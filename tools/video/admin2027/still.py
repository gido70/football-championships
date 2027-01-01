import asyncio,sys
from playwright.async_api import async_playwright
ts=[float(x) for x in sys.argv[1:]]
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
        pg=await br.new_page(viewport={'width':1920,'height':1080})
        await pg.goto('file:///home/claude/vid3/build/v3.html');await pg.evaluate('document.fonts.ready');await pg.wait_for_timeout(800)
        for t in ts:
            await pg.evaluate(f'render({t})');await pg.wait_for_timeout(100);await pg.screenshot(path=f'/tmp/st_{t}.jpg',type='jpeg',quality=80)
        await br.close()
asyncio.run(main())
