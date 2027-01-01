import asyncio,json
from playwright.async_api import async_playwright
TEAM={"id":"t1","tournament_id":"c983ee0c-4434-470d-b0a2-6e6efe1ad650","name_ar":"فريق تجريبي","submitted_by_name":"","coach_name":""}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        # ID card sample
        pg0=await b.new_page(viewport={'width':1000,'height':630})
        css=open('/tmp/fnt/all.css').read().replace('/__fonts/','file:///tmp/fnt/node_modules/@fontsource/')
        await pg0.set_content(f"""<style>{css}body{{margin:0;font-family:Alexandria}}</style><div style="position:relative;width:1000px;height:630px;background:url(file:///home/claude/vid2/imgs/id_raw.png)"><div style="position:absolute;inset:0;display:grid;place-items:center"><div style="transform:rotate(-18deg);font-size:150px;font-weight:800;color:#c0392bcc;border:14px solid #c0392bcc;border-radius:30px;padding:0 50px">نموذج</div></div></div>""")
        await pg0.wait_for_timeout(400);await pg0.screenshot(path='imgs/id_sample.jpg',type='jpeg',quality=90);await pg0.close()
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True,service_workers='block');pg=await ctx.new_page();errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        async def h(route):
            u=route.request.url
            if 'functions/v1/team-submission' in u:
                body=json.loads(route.request.post_data or '{}');a=body.get('action')
                await asyncio.sleep(.3)
                if a in('login','load'): return await route.fulfill(json={"session":"s"*40,"team":TEAM,"players":[]})
                return await route.fulfill(json={"ok":True,"saved":2})
            if ('supabase.min.js' in u) or ('supabase-js' in u): return await route.fulfill(path='/home/claude/qa/stub_pred.js',content_type='application/javascript')
            if 'fonts.googleapis.com/css' in u: return await route.fulfill(path='/tmp/fnt/all.css',content_type='text/css')
            if '/__fonts/' in u: return await route.fulfill(path='/tmp/fnt/node_modules/@fontsource/'+u.split('/__fonts/')[1])
            if u.startswith('http://localhost'): return await route.continue_()
            if 'xlsx' in u or 'sheetjs' in u: return await route.fulfill(body='window.XLSX={}',content_type='application/javascript')
            await route.abort()
        await pg.route('**/*',h)
        k=[0]
        async def shot(name,sel=None,full=False):
            if sel: await pg.eval_on_selector(sel,"e=>e.scrollIntoView({block:'center'})");await pg.wait_for_timeout(350)
            await pg.screenshot(path=f'shots/a_{name}.png',full_page=full);print('shot',name)
        await pg.goto('http://localhost:8790/team-submit.html?token=abcdefghijklmnopqrstuvwxyz');await pg.wait_for_timeout(1200)
        await shot('1_login')
        await pg.type('#codeInput','48271',delay=60);await shot('2_code')
        await pg.click('text=دخول');await pg.wait_for_timeout(1500);await shot('3_form')
        await pg.fill('#adminName','سعيد الكتبي');await pg.fill('#adminNat','إماراتي');await pg.fill('#coachName','خالد المنصوري');await pg.fill('#coachNat','إماراتي')
        await shot('4_admin','#coachName')
        await pg.fill('#p1_name','لاعب نموذج');await pg.fill('#p1_num','10');await pg.fill('#p1_nat','إماراتي');await pg.uncheck('#p1_gk');await pg.select_option('#p1_pos','مهاجم')
        await shot('5_player','#player_1')
        await pg.click('button[onclick="addPlayer()"]');await pg.wait_for_timeout(400)
        await pg.fill('#p2_name','راشد الظاهري');await pg.fill('#p2_num','7');await pg.fill('#p2_nat','إماراتي');await pg.select_option('#p2_pos','وسط')
        await shot('6_player2','#player_2')
        await pg.set_input_files('#bulkPhotoInput',['imgs/10.jpg','imgs/7.jpg','imgs/id_sample.jpg']);await pg.wait_for_timeout(2500)
        await shot('7_tray','#photoTray')
        await pg.screenshot(path='shots/a_full_after_tray.png',full_page=True)
        await pg.click('#photoTray button[data-k="doc"]');await pg.select_option('#photoTray select.tray-p','1');await pg.wait_for_timeout(300);await shot('8_traysel','#photoTray')
        await pg.click('#photoTray .tray-go');await pg.wait_for_timeout(800);await shot('9_linked','#player_1')
        await pg.click('#submitBtn');await pg.wait_for_timeout(1500);await shot('10_saved','#msg')
        await pg.screenshot(path='shots/a_full_end.png',full_page=True)
        print(errs);await b.close()
asyncio.run(main())
