(function(){
  async function send(client,type,matchId,eventId){
    if(!client||!matchId||!['start','goal','yellow_card','red_card','end','test'].includes(type))return {skipped:true};
    try{
      const {data,error}=await client.functions.invoke('send-match-notification',{body:{type,match_id:matchId,event_id:eventId||null}});
      if(error)throw error;
      if(data?.skipped==='test_mode')return {ok:true,test_mode:true}; /* V0.55.2: وضع التجربة ليس خطأ */
      if(!data?.ok)throw new Error(data?.error||'notification_failed');
      return data;
    }catch(error){
      console.warn('تعذر إرسال التنبيه، وتم حفظ بيانات المباراة بصورة طبيعية.',error);
      return {ok:false,error:error?.message||String(error)};
    }
  }
  function message(result){
    if(!result)return '';
    if(result.ok&&result.test_mode)return ' · 🔕 وضع التجربة: لا تُرسل تنبيهات للمشتركين (تعمل بعد إيقاف وضع التجربة)';
    if(result.ok&&result.duplicate)return ' · 🔔 سبق إرسال التنبيه';
    if(result.ok)return ` · 🔔 وصل التنبيه إلى ${Number(result.sent||0)} جهاز`;
    return ' · ⚠️ حُفظ التغيير لكن لم يصل التنبيه؛ أعد المحاولة من إدارة المباراة';
  }
  window.AdminPush={send,message};
})();
