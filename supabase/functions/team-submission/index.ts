import { createClient } from 'npm:@supabase/supabase-js@2.95.0'

const allowedOrigins = new Set([
  'https://gido70.github.io',
  'http://localhost:8000',
  'http://127.0.0.1:8000',
])

function cors(req: Request) {
  const origin = req.headers.get('origin') || ''
  return {
    'Access-Control-Allow-Origin': allowedOrigins.has(origin) ? origin : 'https://gido70.github.io',
    'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    'Vary': 'Origin',
  }
}

function reply(req: Request, body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { ...cors(req), 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' },
  })
}

async function sha256(value: string) {
  const data = new TextEncoder().encode(value)
  const hash = await crypto.subtle.digest('SHA-256', data)
  return Array.from(new Uint8Array(hash)).map((b) => b.toString(16).padStart(2, '0')).join('')
}

function adminClient() {
  const secretKeys = Deno.env.get('SUPABASE_SECRET_KEYS')
  const secret = secretKeys ? JSON.parse(secretKeys).default : Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')
  if (!secret) throw new Error('Server key is unavailable')
  return createClient(Deno.env.get('SUPABASE_URL')!, secret, {
    auth: { persistSession: false, autoRefreshToken: false },
  })
}

async function loadTeam(db: ReturnType<typeof adminClient>, teamId: string) {
  const [{ data: team, error: teamError }, { data: players, error: playersError }] = await Promise.all([
    db.from('teams').select('id,tournament_id,name,name_ar,primary_color,secondary_color,submitted_by_name,admin_nationality,admin_photo_url,admin_doc_url,coach_name,coach_nationality,coach_photo_url,coach_id_url').eq('id', teamId).single(),
    db.from('players').select('*').eq('team_id', teamId).order('created_at', { ascending: true }),
  ])
  if (teamError || playersError) throw teamError || playersError
  return { team, players: players || [] }
}

async function requireSession(db: ReturnType<typeof adminClient>, rawSession: unknown) {
  const session = String(rawSession || '')
  if (session.length < 32) throw new Error('UNAUTHORIZED')
  const sessionHash = await sha256(session)
  const { data, error } = await db.from('team_submission_sessions')
    .select('id,team_id,expires_at,revoked_at')
    .eq('session_hash', sessionHash).maybeSingle()
  if (error || !data || data.revoked_at || new Date(data.expires_at).getTime() <= Date.now()) throw new Error('UNAUTHORIZED')
  await db.from('team_submission_sessions').update({ last_used_at: new Date().toISOString() }).eq('id', data.id)
  return data
}

// V0.43.1: حدّ بسيط لمحاولات الرمز الخاطئة لكل رابط (داخل الذاكرة، أفضل جهد)
const failures = new Map<string, { n: number; at: number }>()
function tooMany(key: string) {
  const f = failures.get(key)
  if (!f) return false
  if (Date.now() - f.at > 15 * 60 * 1000) { failures.delete(key); return false }
  return f.n >= 8
}
function fail(key: string) {
  const f = failures.get(key)
  if (!f || Date.now() - f.at > 15 * 60 * 1000) failures.set(key, { n: 1, at: Date.now() })
  else f.n++
}

async function logChange(db: ReturnType<typeof adminClient>, tournamentId: string, teamId: string, playerId: string | null, action: string, summary: string) {
  const { error } = await db.from('team_roster_changes').insert({ tournament_id: tournamentId, team_id: teamId, player_id: playerId, action, summary: summary.slice(0, 300) })
  if (error) console.error('roster log', error)
}

// V0.49.0: لا يُقبل إلا ملف داخل مجلد الفريق نفسه (يمنع روابط خارجية أو ملفات فريق آخر)
function safePublic(v: unknown, teamId: string): string | null {
  const s = String(v || '').trim()
  if (!s) return null
  const base = `${Deno.env.get('SUPABASE_URL')}/storage/v1/object/public/team-public/team-${teamId}/`
  if (s.startsWith(base) && !s.includes('..')) return s
  // يبقى الرابط القديم المحفوظ إن كان من مخزن الفرق العام (بيانات سابقة)
  if (s.startsWith(`${Deno.env.get('SUPABASE_URL')}/storage/v1/object/public/`) && !s.includes('..')) return s
  return null
}
function safeDoc(v: unknown, teamId: string): string | null {
  const s = String(v || '').trim()
  if (!s) return null
  return s.startsWith(`team-${teamId}/`) && !s.includes('..') ? s : null
}

const POSITIONS = new Set(['حارس مرمى', 'مدافع', 'وسط', 'مهاجم'])

Deno.serve(async (req: Request) => {
  if (req.method === 'OPTIONS') return new Response('ok', { headers: cors(req) })
  if (req.method !== 'POST') return reply(req, { error: 'METHOD_NOT_ALLOWED' }, 405)
  const origin = req.headers.get('origin') || ''
  if (origin && !allowedOrigins.has(origin)) return reply(req, { error: 'ORIGIN_NOT_ALLOWED' }, 403)

  try {
    const body = await req.json()
    const action = String(body.action || '')
    const db = adminClient()

    if (action === 'login') {
      const token = String(body.token || '').trim()
      const code = String(body.code || '').trim()
      if (token.length < 20 || !/^\d{5}$/.test(code)) return reply(req, { error: 'INVALID_CREDENTIALS' }, 401)
      if (tooMany(token)) return reply(req, { error: 'TOO_MANY_ATTEMPTS' }, 429)
      const tokenHash = await sha256(token)
      // V0.49.0: حدّ المحاولات الخاطئة محفوظ في قاعدة البيانات (8 محاولات كل 15 دقيقة لكل رابط)
      const { count: recentFails } = await db.from('team_login_failures').select('id', { count: 'exact', head: true })
        .eq('token_hash', tokenHash).gt('at', new Date(Date.now() - 15 * 60 * 1000).toISOString())
      if ((recentFails || 0) >= 8) return reply(req, { error: 'TOO_MANY_ATTEMPTS' }, 429)
      const [{ data: cred }, codeHash] = await Promise.all([
        db.from('team_submission_credentials').select('team_id,code_hash').eq('token_hash', tokenHash).maybeSingle(),
        sha256(code),
      ])
      if (!cred || cred.code_hash !== codeHash) {
        fail(token)
        await db.from('team_login_failures').insert({ token_hash: tokenHash })
        return reply(req, { error: 'INVALID_CREDENTIALS' }, 401)
      }
      failures.delete(token)
      const rawSession = `${crypto.randomUUID()}${crypto.randomUUID()}`
      const { error } = await db.from('team_submission_sessions').insert({
        team_id: cred.team_id,
        session_hash: await sha256(rawSession),
        expires_at: new Date(Date.now() + 8 * 60 * 60 * 1000).toISOString(),
      })
      if (error) throw error
      return reply(req, { session: rawSession, ...(await loadTeam(db, cred.team_id)) })
    }

    const active = await requireSession(db, body.session)
    if (action === 'load') return reply(req, await loadTeam(db, active.team_id))

    // V0.43.1: لا حذف نهائي — اللاعب يُستبعد (is_active=false) ويمكن إعادته، ويُسجَّل التغيير للإدارة
    if (action === 'delete_player' || action === 'remove_player' || action === 'restore_player') {
      const playerId = String(body.player_id || '')
      const restore = action === 'restore_player'
      const { data: pl, error: plErr } = await db.from('players').select('id,tournament_id,full_name_ar,name,number')
        .eq('id', playerId).eq('team_id', active.team_id).maybeSingle()
      if (plErr) throw plErr
      if (!pl) return reply(req, { error: 'NOT_FOUND' }, 404)
      const { error } = await db.from('players').update({ is_active: restore }).eq('id', playerId).eq('team_id', active.team_id)
      if (error) throw error
      await logChange(db, pl.tournament_id, active.team_id, playerId, restore ? 'restored' : 'removed',
        `${restore ? 'إعادة' : 'استبعاد'}: ${pl.full_name_ar || pl.name}${pl.number ? ' #' + pl.number : ''}`)
      return reply(req, { ok: true })
    }

    // V0.49.0: روابط رفع موقّعة — لا رفع مباشر للعموم إلى المخازن
    if (action === 'upload_urls') {
      const wanted = Array.isArray(body.files) ? body.files.slice(0, 80) : []
      const out: Record<string, unknown>[] = []
      for (const w of wanted) {
        const bucket = String(w?.bucket || '')
        const key = String(w?.key || '').replace(/[^a-zA-Z0-9_-]/g, '').slice(0, 40)
        if (!key || (bucket !== 'team-docs' && bucket !== 'team-public')) continue
        const path = `team-${active.team_id}/${key}-${Date.now()}-${crypto.randomUUID().slice(0, 8)}.jpg`
        const { data, error } = await db.storage.from(bucket).createSignedUploadUrl(path)
        if (error || !data) throw error || new Error('SIGN_FAILED')
        out.push({ key, bucket, path: data.path, token: data.token })
      }
      return reply(req, { files: out })
    }

    if (action === 'save') {
      const { data: teamScope, error: scopeError } = await db.from('teams')
        .select('tournament_id').eq('id', active.team_id).single()
      if (scopeError || !teamScope) throw scopeError || new Error('TEAM_NOT_FOUND')
      const allowedTeam = ['submitted_by_name','admin_nationality','admin_photo_url','admin_doc_url','coach_name','coach_nationality','coach_photo_url','coach_id_url','coach_status','primary_color','secondary_color']
      const teamUpdate: Record<string, unknown> = {}
      for (const key of allowedTeam) if (Object.hasOwn(body.team || {}, key)) teamUpdate[key] = body.team[key]
      // V0.49.0: الصور والوثائق تُقبل فقط من مخازن هذا الفريق نفسه
      for (const key of ['admin_photo_url', 'coach_photo_url']) if (Object.hasOwn(teamUpdate, key)) teamUpdate[key] = safePublic(teamUpdate[key], active.team_id)
      for (const key of ['admin_doc_url', 'coach_id_url']) if (Object.hasOwn(teamUpdate, key)) teamUpdate[key] = safeDoc(teamUpdate[key], active.team_id)
      for (const key of ['submitted_by_name', 'admin_nationality', 'coach_name', 'coach_nationality']) if (Object.hasOwn(teamUpdate, key)) teamUpdate[key] = teamUpdate[key] == null ? null : String(teamUpdate[key]).trim().slice(0, 160) || null
      // V0.61.1: لونا الفريق من صفحة الإداري — يُقبل اللون بصيغة #RRGGBB فقط
      for (const key of ['primary_color', 'secondary_color']) if (Object.hasOwn(teamUpdate, key)) { const v = String(teamUpdate[key] ?? ''); if (/^#[0-9A-Fa-f]{6}$/.test(v)) teamUpdate[key] = v.toUpperCase(); else delete teamUpdate[key] }
      teamUpdate.coach_status = 'pending'
      const { error: teamError } = await db.from('teams').update(teamUpdate).eq('id', active.team_id)
      if (teamError) throw teamError

      const { data: existingRows } = await db.from('players')
        .select('id,full_name_ar,name,number,nationality,position,is_goalkeeper,jersey_photo_url,id_photo_url,submission_status')
        .eq('team_id', active.team_id)
      const existing = new Map((existingRows || []).map((r: Record<string, unknown>) => [String(r.id), r]))
      let saved = 0
      for (const input of Array.isArray(body.players) ? body.players.slice(0, 60) : []) {
        const name = String(input.name || '').trim().slice(0, 160)
        if (!name) continue
        const pos = String(input.position || '').trim()
        const payload: Record<string, unknown> = {
          name,
          full_name_ar: name,
          number: input.number !== null && input.number !== '' && Number.isFinite(Number(input.number)) ? Number(input.number) : null,
          nationality: String(input.nationality || '').trim().slice(0, 100) || null,
          is_goalkeeper: Boolean(input.is_goalkeeper) || pos === 'حارس مرمى',
        }
        // إصلاح V0.43.1: الصور تُحدَّث فقط إذا أُرسلت (رفع جديد أو مسح)، وإلا تبقى كما هي — كانت تُمسح عند كل حفظ
        if (Object.hasOwn(input, 'jersey_photo_url')) payload.jersey_photo_url = safePublic(input.jersey_photo_url, active.team_id)
        if (Object.hasOwn(input, 'id_photo_url')) payload.id_photo_url = safeDoc(input.id_photo_url, active.team_id)
        if (POSITIONS.has(pos)) payload.position = pos
        if (input.id) {
          const old = existing.get(String(input.id)) as Record<string, unknown> | undefined
          if (!old) continue
          const oldName = String(old.full_name_ar || old.name || '')
          const renamed = oldName.trim() !== name
          // الاعتماد يبقى إذا لم يتغير الاسم (رقم/صورة/جنسية/مركز)، ويعود «بانتظار الاعتماد» إذا تغيّر الاسم (لاعب آخر)
          payload.submission_status = renamed ? 'pending' : (old.submission_status || 'pending')
          const diffs: string[] = []
          if (renamed) diffs.push(`الاسم: ${oldName} ← ${name}`)
          if ((old.number ?? null) !== (payload.number ?? null)) diffs.push(`الرقم: ${old.number ?? '—'} ← ${payload.number ?? '—'}`)
          if ((old.nationality || null) !== (payload.nationality || null)) diffs.push('الجنسية')
          if (payload.position && old.position !== payload.position) diffs.push(`المركز: ${payload.position}`)
          if (Object.hasOwn(payload, 'jersey_photo_url') && (old.jersey_photo_url || null) !== (payload.jersey_photo_url || null)) diffs.push('الصورة')
          if (Object.hasOwn(payload, 'id_photo_url') && (old.id_photo_url || null) !== (payload.id_photo_url || null)) diffs.push('الهوية')
          const { error } = await db.from('players').update(payload).eq('id', String(input.id)).eq('team_id', active.team_id)
          if (error) throw error
          if (diffs.length) await logChange(db, teamScope.tournament_id, active.team_id, String(input.id), renamed ? 'renamed' : 'updated', `${name}${payload.number ? ' #' + payload.number : ''} — ${diffs.join('، ')}`)
        } else {
          payload.submission_status = 'pending'
          const { data: ins, error } = await db.from('players').insert({ ...payload, team_id: active.team_id, tournament_id: teamScope.tournament_id }).select('id').single()
          if (error) throw error
          await logChange(db, teamScope.tournament_id, active.team_id, ins?.id || null, 'added', `لاعب جديد: ${name}${payload.number ? ' #' + payload.number : ''}`)
        }
        saved++
      }
      return reply(req, { ok: true, saved })
    }

    return reply(req, { error: 'UNKNOWN_ACTION' }, 400)
  } catch (error) {
    if (error instanceof Error && error.message === 'UNAUTHORIZED') return reply(req, { error: 'SESSION_EXPIRED' }, 401)
    console.error(error)
    return reply(req, { error: 'SERVER_ERROR' }, 500)
  }
})

