-- بدون هذا الربط تفشل قراءة سجل ركلات الترجيح والجزاء الضائعة مع أسماء اللاعبين (سجل الترجيح في إدارة المباراة + تقريرا الجزاء والترجيح)
alter table public.match_penalties_missed add constraint match_penalties_missed_player_id_fkey foreign key (player_id) references public.players(id) on delete set null;
alter table public.match_penalty_shootout add constraint match_penalty_shootout_player_id_fkey foreign key (player_id) references public.players(id) on delete set null;
