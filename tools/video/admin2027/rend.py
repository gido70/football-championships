import asyncio,sys,os,subprocess,shutil
from playwright.async_api import async_playwright
v=sys.argv[1];k=int(sys.argv[2]);a=float(sys.argv[3]);b=float(sys.argv[4]);d=f'/tmp/f_{v}_{k}';shutil.rmtree(d,ignore_errors=True);os.makedirs(d)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
        pg=await br.new_page(viewport={'width':1920,'height':1080})
        await pg.goto(f'file:///home/claude/vid3/build/{v}.html');await pg.evaluate('document.fonts.ready');await pg.wait_for_timeout(800)
        n=round((b-a)*30)
        for i in range(n):
            await pg.evaluate(f'render({a+i/30})');await pg.screenshot(path=f'{d}/{i:05d}.jpg',type='jpeg',quality=92)
        await br.close()
asyncio.run(main())
out=f'/home/claude/vid3/out/{v}_{k:02d}.mp4';tmp=out.replace('.mp4','.tmp.mp4')
r=subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i',f'{d}/%05d.jpg','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-r','30',tmp])
if r.returncode==0: os.replace(tmp,out);shutil.rmtree(d);print('ok',v,k)
