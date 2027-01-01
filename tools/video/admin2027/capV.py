import asyncio,json
from playwright.async_api import async_playwright
TEAM={"id":"t1","tournament_id":"c983ee0c-4434-470d-b0a2-6e6efe1ad650","name_ar":"الصقور","submitted_by_name":"","coach_name":""}
R={}
async def rects(pg,name,sels):
    R[name]=await pg.evaluate("""(sels)=>{const o={};for(const [k,s] of Object.entries(sels)){const e=typeof s==='string'?document.querySelector(s):null;if(!e){o[k]=null;continue}const r=e.getBoundingClientRect();o[k]=[Math.round(r.left),Math.round(r.top+scrollY),Math.round(r.width),Math.round(r.height)]}o._h=document.documentElement.scrollHeight;return o}""",sels)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True,service_workers='block');pg=await ctx.new_page();errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        async def h(route):
            u=route.request.url
            if 'functions/v1/team-submission' in u:
                body=json.loads(route.request.post_data or '{}');a=body.get('action')
                if a in('login','load'): return await route.fulfill(json={"session":"s"*40,"team":TEAM,"players":[]})
                if a=='upload_urls': return await route.fulfill(json={"ok":True,"files":[]})
                n=len(body.get('players') or [])
                return await route.fulfill(json={"ok":True,"saved":n or 5,"files":[]})
            if ('supabase.min.js' in u) or ('supabase-js' in u): return await route.fulfill(path='/home/claude/qa/stub_pred.js',content_type='application/javascript')
            if 'fonts.googleapis.com/css' in u: return await route.fulfill(path='/tmp/fnt/all.css',content_type='text/css')
            if '/__fonts/' in u: return await route.fulfill(path='/tmp/fnt/node_modules/@fontsource/'+u.split('/__fonts/')[1])
            if 'jszip' in u: return await route.fulfill(path='/tmp/jszip.min.js',content_type='application/javascript')
            if u.startswith('http://localhost'): return await route.continue_()
            await route.abort()
        await pg.route('**/*',h)
        await pg.goto('http://localhost:8790/team-submit.html?token=abcdefghijklmnopqrstuvwxyz');await pg.wait_for_timeout(1500)
        await pg.screenshot(path='shots/v_login.png');await rects(pg,'login',{'code':'#codeInput','btn':'button.submit-btn'})
        await pg.fill('#codeInput','48271');await pg.wait_for_timeout(200);await pg.screenshot(path='shots/v_code.png')
        await pg.click('button.submit-btn');await pg.wait_for_timeout(1800)
        await pg.screenshot(path='shots/v_top.png',full_page=True)
        await rects(pg,'top',{'guide':'#guideBox','warn':'.guide .warnbox','info':'.guide .infobox','steps':'.steps','hd':'.hd','sec1':'.sec-h','colors':'[onclick*="pickColor"]'})
        await pg.click("[onclick=\"pickColor('c1','#C62828')\"]");await pg.wait_for_timeout(300);await pg.click("[onclick=\"pickColor('c2','#FFFFFF')\"]");await pg.wait_for_timeout(400)
        await pg.screenshot(path='shots/v_colors.png',full_page=True)
        await rects(pg,'colors',{'c1':"[onclick=\"pickColor('c1','#C62828')\"]",'c2':"[onclick=\"pickColor('c2','#FFFFFF')\"]",'kit':'.kit','note':'.kit ~ *','admin':'#adminName','coach':'#coachName'})
        await pg.fill('#adminName','سالم عبدالله الكتبي');await pg.fill('#adminNat','الإمارات');await pg.fill('#coachName','يوسف أحمد الحمادي');await pg.fill('#coachNat','الإمارات')
        for key,f in [('adminPhoto','admin.jpg'),('adminDoc','11-id.jpg'),('coachPhoto','coach.jpg'),('coachDoc','11-id.jpg')]:
            el=await pg.query_selector(f'#{key}_box input[type=file]')
            if el: await el.set_input_files('imgs/'+f);await pg.wait_for_timeout(700)
        await pg.wait_for_timeout(800)
        await pg.screenshot(path='shots/v_staff.png',full_page=True)
        await rects(pg,'staff',{'admin':'#adminName','adminNat':'#adminNat','adminPhoto':'#adminPhoto_box','adminDoc':'#adminDoc_box','coach':'#coachName','coachPhoto':'#coachPhoto_box','secPhotos':'#secPhotos','modeBulk':'#modeBulk','modeSingle':'#modeSingle'})
        await pg.click('#modeBulk');await pg.wait_for_timeout(400)
        await pg.screenshot(path='shots/v_mode.png',full_page=True)
        await rects(pg,'mode',{'modeBulk':'#modeBulk','modeSingle':'#modeSingle','note':'#modeNote','bulk':'#bulkBox','bulkWarn':'#bulkBox .warnbox','bulkBtn':'#bulkBox label, #bulkBox button'})
        fs=['imgs/'+x for x in ['7.jpg','1-id.jpg','4.jpg','IMG_2231.jpg','10-id.jpg','1.jpg','9.jpg','4-id.jpg','11-id.jpg','7-id.jpg','10.jpg','9-id.jpg']]
        await pg.set_input_files('#bulkPhotoInput',fs);await pg.wait_for_timeout(5000)
        await pg.screenshot(path='shots/v_bulk.png',full_page=True)
        await rects(pg,'bulk',{'msg':'#bulkPhotoMsg','tray':'#photoTray','tray1':'.tray-item','cards':'#playersWrap','p1':'#player_1','pst1':'#pst1'})
        # assign tray image to #11 as photo
        await pg.evaluate("""()=>{const t=document.querySelector('.tray-item');if(!t)return;const sel=t.querySelector('.tray-p');const o=[...sel.options].find(o=>o.text.startsWith('#11'));if(o){sel.value=o.value;sel.dispatchEvent(new Event('change',{bubbles:true}))}}""")
        await pg.wait_for_timeout(300);await pg.screenshot(path='shots/v_traysel.png',full_page=True)
        await rects(pg,'traysel',{'tray1':'.tray-item','sel':'.tray-item .tray-p','go':'.tray-item .tray-go'})
        await pg.click('.tray-item .tray-go');await pg.wait_for_timeout(2000)
        names={'1':('سالم راشد الكعبي','الإمارات','حارس مرمى'),'4':('محمد علي المنصوري','الإمارات','مدافع'),'7':('خالد سعيد الشامسي','الإمارات','وسط'),'9':('عبدالله حمد الظاهري','الإمارات','مهاجم'),'10':('أحمد يوسف النعيمي','الإمارات','وسط'),'11':('حمدان سالم المزروعي','الإمارات','مهاجم')}
        ks=await pg.evaluate("[...document.querySelectorAll('.player-card')].map(c=>[c.id.split('_')[1],document.getElementById('p'+c.id.split('_')[1]+'_num').value])")
        for k,num in ks:
            if num in names:
                n,nat,pos=names[num];await pg.fill(f'#p{k}_name',n);await pg.fill(f'#p{k}_nat',nat);await pg.select_option(f'#p{k}_pos',pos)
        await pg.wait_for_timeout(400)
        await pg.screenshot(path='shots/v_names.png',full_page=True)
        first=ks[0][0];sec=ks[1][0]
        await rects(pg,'names',{'c1':f'#player_{first}','name1':f'#p{first}_name','num1':f'#p{first}_num','pos1':f'#p{first}_pos','pst1':f'#pst{first}','c2':f'#player_{sec}','num2':f'#p{sec}_num','add':'#playersWrap ~ *','sec4':'#playersWrap'})
        # duplicate pick on second card: choose number of first
        await pg.select_option(f'#p{sec}_num','1');await pg.wait_for_timeout(500)
        await pg.screenshot(path='shots/v_dup.png',full_page=True)
        await rects(pg,'dup',{'c2':f'#player_{sec}','num2':f'#p{sec}_num','msg':f'#player_{sec} .num-dup-msg'})
        await pg.select_option(f'#p{sec}_num','4');await pg.wait_for_timeout(300)
        await rects(pg,'save0',{'info':'#confirmMatch','box':'label.confirm','btn':'#submitBtn','infobox':'#submitBtn'})
        await pg.check('#confirmMatch');await pg.wait_for_timeout(200)
        await pg.screenshot(path='shots/v_confirm.png',full_page=True)
        await pg.click('#submitBtn');await pg.wait_for_timeout(2500)
        await pg.screenshot(path='shots/v_saved.png',full_page=True)
        await rects(pg,'saved',{'box':'label.confirm','btn':'#submitBtn','msg':'#msg','infobox':'label.confirm'})
        json.dump(R,open('rects.json','w'),ensure_ascii=False,indent=1)
        print('errs',errs);await b.close()
asyncio.run(main())
