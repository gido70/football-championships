-- خانات الأدوار الإقصائية قبل معرفة الفريق: #3 = المركز 3، 1A = أول المجموعة A، W41/L41 = فائز/خاسر المباراة 41
alter table public.matches add column if not exists home_slot text, add column if not exists away_slot text;
