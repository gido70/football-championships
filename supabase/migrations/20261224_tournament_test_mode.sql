-- وضع التجربة للبطولة: لا تنبيهات (send-match-notification)، لا أخبار تلقائية (auto_general_news)، لا توقعات (sync_match_to_predictions)، ومبارياتها لا تظهر في الرئيسية.
alter table public.tournaments add column if not exists test_mode boolean not null default false;
-- auto_general_news: أُضيف شرط "or is_test" بعد قراءة auto_news_enabled.
-- private.sync_match_to_predictions: أُضيف بعد شرط التفعيل:
--   if exists(select 1 from public.tournaments t where t.id=new.tournament_id and t.test_mode) then return new; end if;
