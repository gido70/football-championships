CREATE OR REPLACE FUNCTION private.prediction_stage_key(p_stage text, p_round text)
 RETURNS text
 LANGUAGE plpgsql
 IMMUTABLE
 SET search_path TO 'pg_catalog', 'public', 'private'
AS $function$
declare
  s text:=lower(regexp_replace(coalesce(p_stage,''),'[ -]+','_','g'));
  r text:=lower(regexp_replace(coalesce(p_round,''),'[ -]+','_','g'));
begin
  if r in ('quarter_final','quarterfinal','ربع_النهائي') or s in ('quarter_final','quarterfinal','qf') then return 'quarterfinal';
  elsif r in ('semi_final','semifinal','نصف_النهائي') or s in ('semi_final','semifinal','sf') then return 'semifinal';
  elsif r in ('third_place','thirdplace','المركز_الثالث') or s in ('third_place','thirdplace','bronze') then return 'third_place';
  elsif r in ('final','النهائي') or s in ('final','f') then return 'final';
  elsif r in ('round_of_16','roundof16','last_16','دور_الـ16','دور_16','دور_الستة_عشر')
     or s in ('round_of_16','roundof16','last_16','r16') then return 'round_of_16';
  elsif r in ('group','groups','المجموعات','دور_المجموعات') and s ~ '^[a-z]$' then return 'group_'||s;
  elsif r in ('group','groups','المجموعات','دور_المجموعات') then return 'group';
  elsif s<>'' then return s;
  elsif r<>'' then return r;
  else return 'round';
  end if;
end
$function$
;
