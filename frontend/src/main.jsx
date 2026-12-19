import React, { useEffect, useState, useRef } from 'react';
import { createRoot } from 'react-dom/client';
import { req, blob } from './api.js';
import './style.css';

const titles = { queued: 'En cola', running: 'Procesando', succeeded: 'Completado', failed: 'Error', draft: 'Borrador', approved: 'Aprobado' };
const fsec = n => Number.isFinite(Number(n)) ? Number(n).toFixed(2).replace(/\.00$/, '') + ' s' : '—';
const fbytes = n => n ? (n / 1024 / 1024).toFixed(1) + ' MB' : '—';
const date = s => s ? new Date(s).toLocaleString('es-ES') : '—';
const presetOptions = [['vertical_720p', 'Vertical · 720 × 1280'], ['vertical_1080p', 'Vertical · 1080 × 1920'], ['horizontal_720p', 'Horizontal · 1280 × 720'], ['square_720p', 'Cuadrado · 720 × 720']];
const empty = () => ({ segments: [], audio: null, preserve_original_audio: true, output: { preset: 'vertical_720p', fps: 30 } });
const Tab = ({ label, onClick, active }) => <button className={'tab ' + (active ? 'active' : '')} onClick={onClick}>{label}</button>;
const Pill = ({ status }) => <span className={'pill ' + status}>{titles[status] || status}</span>;

function Thumbnail({ token, base, asset }) {
    const [url, setUrl] = useState(null);
    useEffect(() => {
        let alive = true, local = null; setUrl(null);
        if (asset?.id) blob(token, base + '/media/' + asset.id + '/thumbnail').then(data => {
            if (alive) { local = URL.createObjectURL(data); setUrl(local) }
        }).catch(() => { });
        return () => { alive = false; if (local) URL.revokeObjectURL(local) };
    }, [token, base, asset?.id]);
    return url ? <img className="thumb" src={url} alt="" /> : <div className="thumb placeholder">▶</div>;
}

function App() {
    const [token, setToken] = useState(''), [input, setInput] = useState(''), [projects, setProjects] = useState([]), [pid, setPid] = useState('');
    const [tab, setTab] = useState('Montaje'), [assets, setAssets] = useState([]), [plans, setPlans] = useState([]), [jobs, setJobs] = useState([]), [audits, setAudits] = useState([]), [manifests, setManifests] = useState([]), [studies, setStudies] = useState([]);
    const [model, setModel] = useState(null), [busy, setBusy] = useState(''), [err, setErr] = useState(''), [notice, setNotice] = useState('');
    const [name, setName] = useState(''), [plan, setPlan] = useState(empty), [selected, setSelected] = useState(null), [prompt, setPrompt] = useState(''), [autoAdd, setAutoAdd] = useState(true);
    const [preview, setPreview] = useState(null), [docIds, setDocIds] = useState([]), [studyTitle, setStudyTitle] = useState(''), [objective, setObjective] = useState(''), [studyResult, setStudyResult] = useState(null);
    const [storyPrompt, setStoryPrompt] = useState('Crea un guion de cuatro escenas de ocho segundos sobre cómo organizar un proyecto. Una sola intervención por escena, español de España.'), [story, setStory] = useState(null);
    const [validation, setValidation] = useState(null), [loginBusy, setLoginBusy] = useState(false), [previewBusy, setPreviewBusy] = useState(false);
    const [playing, setPlaying] = useState(false), [previewError, setPreviewError] = useState('');
    const mediaPlayer = useRef(null); const previewRef = useRef(null); const requestVersion = useRef(0); const activePid = useRef(''); activePid.current = pid;
    const call = (path, opt) => req(token, path, opt); const base = '/projects/' + pid;
    const current = projects.find(x => x.id === pid);
    const actionsDisabled = !!busy;

    async function execute(label, fn) { setBusy(label); setErr(''); setNotice(''); try { await fn(); } catch (e) { setErr(e.message); } finally { setBusy(''); } }
    async function login(e) { e.preventDefault(); setLoginBusy(true); setErr(''); try { let x = await req(input.trim(), '/session'); if (x.actor !== 'user') throw Error('Usa LAB_TOKEN, no MCP_TOKEN.'); let ps = await req(input.trim(), '/projects'); setToken(input.trim()); setInput(''); setProjects(ps); setPid(ps[0]?.id || ''); } catch (e) { setErr(e.message) } finally { setLoginBusy(false) } }

    async function refresh(p = pid) {
        if (!p || !token) return;
        const v = ++requestVersion.current;
        const prefix = '/projects/' + p;
        const [a, b, c, d, e, f] = await Promise.all(['media', 'plans', 'jobs', 'audit', 'manifests', 'studies'].map(q => call(prefix + '/' + q)));
        if (v !== requestVersion.current || activePid.current !== p) return;
        setAssets(a); setPlans(b); setJobs(c); setAudits(d); setManifests(e); setStudies(f);
    }

    function cleanupPreview() { if (previewRef.current) URL.revokeObjectURL(previewRef.current); previewRef.current = null; setPreview(null); setPlaying(false); setPreviewError('') }

    useEffect(() => { setAssets([]); setPlans([]); setJobs([]); setAudits([]); setManifests([]); setStudies([]); setPlan(empty()); setPrompt(''); setSelected(null); setDocIds([]); setStudyResult(null); setStory(null); setValidation(null); cleanupPreview(); if (pid && token) refresh(pid).catch(e => setErr(e.message)); }, [pid, token]);
    useEffect(() => { if (!token) return; const tick = () => call('/ai/status').then(setModel).catch(() => setModel(null)); tick(); const id = setInterval(tick, 12000); return () => clearInterval(id) }, [token]);
    useEffect(() => { if (!pid || !token) return; const interval = setInterval(() => call(base + '/jobs').then(x => { if (activePid.current === pid) setJobs(x) }).catch(() => { }), 2500); return () => clearInterval(interval) }, [pid, token]);
    useEffect(() => () => { if (previewRef.current) URL.revokeObjectURL(previewRef.current) }, []);
    useEffect(() => { setPlaying(false) }, [tab]);
    const vid = assets.filter(x => x.kind === 'video'), audio = assets.filter(x => x.kind === 'audio'), pdf = assets.filter(x => x.kind === 'pdf');
    const duration = plan.segments.reduce((s, x) => s + Math.max(0, Number(x.end_s) - Number(x.start_s)), 0);
    function edit(fn) { setPlan(fn); setSelected(null); setValidation(null) }
    function choosePlan(x) { setSelected(x); setPlan({ ...x.plan, preserve_original_audio: x.plan.preserve_original_audio ?? false }); setValidation(null); setTab('Montaje'); setNotice('Plan cargado. Si lo editas, deberás guardar un nuevo borrador.') }
    const selectedIds = [...new Set([...plan.segments.map(x => x.media_id), ...(plan.audio ? [plan.audio.media_id] : [])])];
    const examplePrompt = plan.segments.length ? 'Monta ' + plan.segments.length + ' ' + (plan.segments.length === 1 ? 'clip' : 'clips') + ' en el orden seleccionado (' + fsec(duration) + '). ' + (plan.preserve_original_audio ? 'Conserva el audio original. ' : 'Silencia el audio original. ') + (plan.audio ? 'Mezcla la banda sonora seleccionada con volumen ' + Math.round(plan.audio.gain * 100) + '%. ' : 'Sin música adicional. ') + 'Usa formato ' + presetOptions.find(p => p[0] === plan.output.preset)?.[1] + '.' : '';

    function addClip(x) {
        if (plan.segments.length >= 20 || duration + x.meta.duration_s > 300) { setErr('El montaje admite hasta 20 clips y 300 segundos. Recorta o quita un segmento primero.'); return }
        edit(p => ({ ...p, segments: [...p.segments, { media_id: x.id, start_s: 0, end_s: x.meta.duration_s }] }))
    }

    async function deleteAsset(a) {
        if (!window.confirm('¿Eliminar "' + a.name + '" de la biblioteca? No se eliminará si pertenece a un plan o estudio guardado.')) return;
        await execute('Eliminando recurso…', async () => {
            const r = await call(base + '/media/' + a.id, { method: 'DELETE' });
            if (plan.segments.some(s => s.media_id === a.id) || plan.audio?.media_id === a.id)
                edit(p => ({ ...p, segments: p.segments.filter(s => s.media_id !== a.id), audio: p.audio?.media_id === a.id ? null : p.audio }));
            setDocIds(x => x.filter(id => id !== a.id));
            if (preview?.assetId === a.id) cleanupPreview();
            await refresh(); setNotice(r.file_removed ? 'Recurso eliminado.' : 'Recurso retirado del catálogo; el archivo residual requiere revisión de almacenamiento.');
        });
    }

    function renderAsset(a) {
        return <div key={a.id} className="asset">
            <div className={'asset-icon ' + a.kind}>{a.kind === 'video' ? '▶' : a.kind === 'audio' ? '♫' : 'PDF'}</div>
            <div className="asset-meta"><strong title={a.name}>{a.name}</strong><small>{a.kind === 'pdf' ? fbytes(a.size_bytes) : fsec(a.meta.duration_s) + ' · ' + (a.meta.width ? a.meta.width + ' × ' + a.meta.height : fbytes(a.size_bytes))}{a.kind === 'video' && a.meta.has_audio ? ' · voz/audio' : ''}</small></div>
            {a.kind === 'video' && <button title="Añadir a montaje" aria-label={"Añadir " + a.name + " al montaje"} disabled={actionsDisabled} onClick={() => addClip(a)}>+</button>}
            {a.kind === 'audio' && <button title="Añadir como banda sonora" aria-label={"Añadir " + a.name + " como música"} disabled={actionsDisabled} onClick={() => edit(p => ({ ...p, audio: { media_id: a.id, gain: .25 } }))}>+</button>}
            {a.kind !== 'pdf' && <button title="Cargar vista previa" aria-label={"Vista previa de " + a.name} disabled={previewBusy || actionsDisabled} onClick={() => showPreview(a)}>▶</button>}
            <button className="danger" title="Eliminar recurso" aria-label={"Eliminar " + a.name} disabled={actionsDisabled || previewBusy} onClick={() => deleteAsset(a)}>×</button>
        </div>
    }

    function renderGroup(label, items, note) { return <section className="asset-group"><h3>{label} <small>{items.length}</small></h3>{note && <p className="group-note">{note}</p>}{items.map(renderAsset)}</section> }

    function move(i, delta) { edit(p => { let s = [...p.segments], j = i + delta; if (j < 0 || j >= s.length) return p;[s[i], s[j]] = [s[j], s[i]]; return { ...p, segments: s } }) }
    function changeSeg(i, k, v) { edit(p => ({ ...p, segments: p.segments.map((x, j) => i === j ? { ...x, [k]: Number(v) } : x) })) }

    async function loadPreview(path, name, kind, source, assetId = null) {
        if (previewBusy) return;
        const projectAtStart = pid;
        setPreviewBusy(true); setErr(''); cleanupPreview();
        try {
            const data = await blob(token, path), url = URL.createObjectURL(data);
            if (activePid.current !== projectAtStart) { URL.revokeObjectURL(url); return }
            previewRef.current = url; setPreview({ url, name, kind, source, assetId }); setPlaying(false);
            if (source === 'export') setTab('Exportaciones');
        } catch (e) { setErr(e.message) } finally { setPreviewBusy(false) }
    }

    async function showPreview(a) { await loadPreview(base + '/media/' + a.id + '/file', a.name, a.kind, 'asset', a.id) }
    async function showResult(j) { await loadPreview(base + '/jobs/' + j.id + '/download', 'Montaje ' + j.id.slice(0, 8) + '.mp4', 'video', 'export') }

    async function togglePlayback() {
        const el = mediaPlayer.current; if (!el) return;
        if (!el.paused) { el.pause(); return }
        try { setPreviewError(''); await el.play() } catch { setPreviewError('No se pudo iniciar el vídeo. Prueba los controles del reproductor o descarga el MP4.') }
    }

    function renderPlayer(info) {
        if (!info) return <div className="screen"><div className="screen-empty"><span>▷</span><p>Pulsa ▶ en un recurso de la biblioteca para verlo aquí.</p></div></div>;
        const events = { onPlay: () => setPlaying(true), onPause: () => setPlaying(false), onEnded: () => setPlaying(false), onError: () => { setPlaying(false); setPreviewError('El navegador no puede reproducir este archivo. Prueba a exportarlo a MP4 o descargar el resultado.') } };
        return <><div className="screen">{info.kind === 'video' ? <video key={info.url} ref={mediaPlayer} controls preload="metadata" playsInline src={info.url} {...events} /> : <audio key={info.url} ref={mediaPlayer} controls preload="metadata" src={info.url} {...events} />}</div>
            <div className="player-actions"><button disabled={previewBusy} onClick={togglePlayback}>{playing ? '❚❚ Pausar' : '▶ Reproducir'}</button><span className="muted small">{info.source === 'export' ? 'MP4 final' : 'Recurso individual'}</span></div>
            {previewError && <p role="alert" className="player-error">{previewError}</p>}</>
    }

    async function quickExport() {
        await execute('Validando montaje…', async () => {
            const check = await call(base + '/plans/validate', { method: 'POST', body: plan });
            setValidation(check);
            const names = plan.segments.map((seg, i) => (i + 1) + '. ' + (vid.find(a => a.id === seg.media_id)?.name || seg.media_id) + ' (desde ' + fsec(seg.start_s) + ' hasta ' + fsec(seg.end_s) + ')').join('\n');
            const sound = plan.audio ? (audio.find(a => a.id === plan.audio.media_id)?.name || 'Pista seleccionada') + ' · volumen ' + Math.round(plan.audio.gain * 100) + '%' : 'Sin banda sonora';
            if (!window.confirm('¿Apruebas crear este vídeo MP4?\n\n' + names + '\n\nDuración: ' + fsec(duration) + '\nBanda sonora: ' + sound + '\nFormato: ' + check.width + ' × ' + check.height + ' · ' + plan.output.fps + ' FPS\nAudio de los clips: ' + (plan.preserve_original_audio ? 'Conservar' : 'Silenciar'))) { setNotice('Exportación cancelada. El montaje no ha cambiado.'); return }
            let p = selected;
            if (!p) {
                setBusy('Guardando borrador…');
                p = await call(base + '/plans', { method: 'POST', body: plan }); setSelected(p);
            }
            if (p.status === 'draft') {
                setBusy('Aprobando el plan confirmado…');
                p = await call(base + '/plans/' + p.id + '/approve', { method: 'POST', body: { plan_hash: p.plan_hash } }); setSelected(p);
            }
            setBusy('Solicitando exportación…');
            await call(base + '/plans/' + p.id + '/export', { method: 'POST', body: { plan_hash: p.plan_hash } });
            await refresh(); setTab('Exportaciones'); setNotice('Creando el vídeo. Cuando termine, podrás reproducirlo o descargarlo.');
        })
    }

    async function download(j) { await execute('Descargando…', async () => { const data = await blob(token, base + '/jobs/' + j.id + '/download'); let url = URL.createObjectURL(data), a = document.createElement('a'); a.href = url; a.download = 'montaje-' + j.id.slice(0, 8) + '.mp4'; a.click(); setTimeout(() => URL.revokeObjectURL(url), 2000) }) }

    async function upload(e) {
        const files = Array.from(e.target.files || []); e.target.value = ''; if (!files.length) return;
        await execute('Importando recursos…', async () => {
            let accepted = [], failed = [], added = [], seconds = duration, count = plan.segments.length;
            for (const file of files) {
                try {
                    const form = new FormData(); form.append('file', file);
                    const asset = await call(base + '/media', { method: 'POST', body: form }); accepted.push(asset);
                    if (autoAdd && asset.kind === 'video' && count < 20 && seconds + asset.meta.duration_s <= 300) {
                        added.push({ media_id: asset.id, start_s: 0, end_s: asset.meta.duration_s }); count++; seconds += asset.meta.duration_s;
                    }
                } catch (error) { failed.push(file.name + ': ' + error.message) }
            }
            if (added.length) edit(p => ({ ...p, segments: [...p.segments, ...added] }));
            await refresh();
            const unadded = autoAdd ? accepted.filter(a => a.kind === 'video').length - added.length : 0;
            setNotice(accepted.length + ' archivo(s) importado(s); ' + added.length + ' vídeo(s) añadido(s) al montaje.' + (unadded ? ' ' + unadded + ' vídeo(s) quedan en biblioteca por los límites del montaje.' : ''));
            if (failed.length) setErr(failed.join(' | '));
        })
    }

    const loginPage = <main className="login"><div className="login-card"><div className="identity"><div className="mark">P</div><div><h1>Pensar y Crear Lab</h1><p>Tu espacio local de creación</p></div></div><p>Introduce el token del usuario definido como <code>LAB_TOKEN</code> en el archivo <code>.env</code>.</p><form onSubmit={login}><label>Token de acceso<input type="password" autoComplete="off" value={input} onChange={e => setInput(e.target.value)} required /></label><button className="primary" disabled={loginBusy}>{loginBusy ? 'Conectando…' : 'Entrar al laboratorio'}</button></form>{err && <div role="alert" className="alert error">{err}</div>}<p className="muted small">El token se conserva solo en memoria durante esta sesión.</p></div></main>;

    if (!token) return loginPage;

    return <div className="shell">
        <header><div className="identity"><div className="mark">P</div><div><strong>Pensar y Crear Lab</strong><small>Versión 1.0.4</small></div></div><div className="header-right"><span className={'status ' + (model?.ready ? 'ready' : '')}>{model?.ready ? '● Ollama listo' : '○ IA no disponible'}</span><button onClick={() => { cleanupPreview(); setToken(''); setPid(''); setErr(''); setNotice('') }}>Salir</button></div></header>
        <div className="workspace">
            <aside className="sidebar"><div className="sidehead"><h2>Proyectos</h2><button disabled={actionsDisabled} onClick={() => execute('Actualizando…', async () => { setProjects(await call('/projects')); await refresh() })} title="Actualizar proyectos">↻</button></div>
                <form className="new-project" onSubmit={e => { e.preventDefault(); execute('Creando proyecto…', async () => { let p = await call('/projects', { method: 'POST', body: { name: name.trim(), description: '' } }); setProjects(await call('/projects')); setName(''); setPid(p.id); setTab('Montaje'); setNotice('Proyecto creado.'); }) }}><input aria-label="Nombre del proyecto" placeholder="Nuevo proyecto" value={name} onChange={e => setName(e.target.value)} maxLength={100} required /><button className="primary" disabled={actionsDisabled || !name.trim()} title="Crear proyecto">+</button></form>
                <nav>{projects.map(p => <button key={p.id} className={'project ' + (pid === p.id ? 'chosen' : '')} disabled={actionsDisabled} onClick={() => { setPid(p.id); setTab('Montaje'); setErr(''); setNotice('') }}><span className="folder">▰</span><span>{p.name}</span></button>)}</nav>
                <div className="sidebar-foot">Datos almacenados localmente<br /><span className="muted">PostgreSQL · Docker · Ollama</span></div>
            </aside>
            <main className="content">
                {!current ? <div className="empty-start"><h1>Empieza creando un proyecto</h1><p>Importa tus clips o genera una colección de prueba de 32 segundos.</p></div> : <>
                    <div className="topline"><div><p className="eyebrow">PROYECTO</p><h1>{current.name}</h1></div><button onClick={() => execute('Actualizando…', async () => { await refresh(); setNotice('Proyecto actualizado.') })} disabled={actionsDisabled}>Actualizar</button></div>
                    <nav className="tabs">{['Montaje', 'Guion IA', 'Estudio documental', 'Exportaciones', 'Auditoría'].map(t => <Tab key={t} label={t} active={tab === t} onClick={() => setTab(t)} />)}</nav>
                    {busy && <div role="status" className="alert working">{busy}</div>}{err && <div role="alert" className="alert error">{err}<button onClick={() => setErr('')}>×</button></div>}{notice && <div role="status" className="alert success">{notice}<button onClick={() => setNotice('')}>×</button></div>}
                    {tab === 'Montaje' && <>
                        <section className="workflow panel"><div><h2>Crear un vídeo</h2><p className="muted small">1. Importa tus vídeos. 2. Revisa la línea de tiempo y el audio. 3. Crea y confirma el MP4.</p><p className="workflow-count">{plan.segments.length} clips · {fsec(duration)} de montaje {plan.audio ? '· Con banda sonora' : ''}</p></div><div className="workflow-buttons"><button disabled={actionsDisabled || !plan.segments.length} onClick={() => { if (window.confirm('¿Vaciar el montaje actual? Los archivos importados y los planes guardados se conservan.')) { edit(() => empty()); setNotice('Montaje vacío. Añade tus clips desde la biblioteca.') } }}>Limpiar montaje</button><button className="primary" disabled={actionsDisabled || !plan.segments.length} onClick={quickExport}>Crear vídeo MP4</button></div></section>
                        <div className="edit-grid">
                            <section className="panel library">
                                <div className="panel-head"><h2>Biblioteca</h2><span className="muted">{assets.length} recursos</span></div>
                                <div className="import"><label className="button primary filebutton">Importar archivos<input type="file" multiple accept=".mp4,.mov,.webm,.mkv,.m4v,.wav,.mp3,.m4a,.aac,.flac,.ogg,.pdf" onChange={upload} disabled={actionsDisabled} /></label>
                                    <label className="inline-check"><input type="checkbox" checked={autoAdd} onChange={e => setAutoAdd(e.target.checked)} disabled={actionsDisabled} /> Añadir vídeos importados al montaje</label></div>
                                <div className="asset-list">
                                    {renderGroup('Mis archivos', assets.filter(a => a.origin === 'imported'), assets.some(a => a.origin === 'imported') ? '' : 'Importa tus vídeos, música o PDF.')}
                                    {assets.some(a => !a.origin || a.origin === 'legacy') && renderGroup('Recursos anteriores', assets.filter(a => !a.origin || a.origin === 'legacy'), 'Importados antes de esta versión; origen no registrado.')}
                                    {renderGroup('Material de prueba', assets.filter(a => a.origin === 'demo'), 'Clips de colores y audio sintético, no proceden de tus vídeos.')}
                                    <button className="demo-button" disabled={actionsDisabled} onClick={() => execute('Generando material de prueba…', async () => { await call(base + '/demo', { method: 'POST' }); await refresh(); setNotice('Material de prueba creado en su sección. No se ha modificado el montaje. Puedes añadirlo con +.') })}>Generar material de prueba</button>
                                </div>
                            </section>
                            <section className="panel preview-panel"><div className="panel-head"><h2>Vista previa</h2><small className="muted preview-name" title={preview?.source === 'asset' ? preview.name : ''}>{(preview?.source === 'asset' && preview.name) || 'Recurso individual'}</small></div>{renderPlayer(preview?.source === 'asset' ? preview : null)}<div className="preview-footer"><span>{fsec(duration)} de montaje</span><span>{presetOptions.find(p => p[0] === plan.output.preset)?.[1]}</span></div></section>
                            <section className="panel ai"><div className="panel-head"><h2>Asistente de edición</h2><span className={'pill ' + (model?.ready ? 'approved' : 'draft')}>{model?.ready ? 'Local' : 'No listo'}</span></div>
                                <p>La IA trabaja solo con los vídeos y el audio seleccionados en el montaje. Propone un plan; FFmpeg genera el vídeo.</p>
                                <p className="muted small">{plan.segments.length ? plan.segments.length + ' clips seleccionados · ' + fsec(duration) : 'Añade al menos un vídeo a la línea de tiempo.'}</p>
                                <textarea aria-label="Instrucciones para IA" value={prompt} placeholder={examplePrompt || 'Describe qué quieres hacer con tus vídeos.'} onChange={e => setPrompt(e.target.value)} rows={6} maxLength={2000} />
                                {plan.segments.length > 0 && <button disabled={actionsDisabled} onClick={() => setPrompt(examplePrompt)}>Usar sugerencia del montaje</button>}
                                <button className="primary" disabled={actionsDisabled || !model?.ready || !plan.segments.length || prompt.trim().length < 5} onClick={() => execute('Ollama está preparando el plan…', async () => { let p = await call(base + '/ai/plan', { method: 'POST', body: { prompt, media_ids: selectedIds } }); await refresh(); choosePlan(p); setNotice('Borrador IA generado. Revísalo antes de aprobar.') })}>Generar propuesta IA</button>{!model?.ready && <p className="muted small">Modelo: {model?.model || 'Ollama'}. Descárgalo mediante el comando indicado en README. La edición manual sigue disponible.</p>}</section>
                        </div>
                        <section className="panel timeline"><div className="panel-head"><div><h2>Línea de tiempo</h2><small className="muted">Orden y recortes de los clips · {plan.segments.length} segmentos</small></div><div className="duration">{fsec(duration)}</div></div>
                            {plan.segments.length > 0 && <div className="filmstrip" aria-label="Línea de tiempo visual">{plan.segments.map((seg, i) => {
                                const a = vid.find(x => x.id === seg.media_id), start = plan.segments.slice(0, i).reduce((n, x) => n + Math.max(0, x.end_s - x.start_s), 0);
                                return <button className="filmclip" key={i + '-' + seg.media_id} title={a?.name || seg.media_id} disabled={!a || previewBusy || actionsDisabled} onClick={() => showPreview(a)}>
                                    <span className="timecode">{fsec(start)} → {fsec(start + Math.max(0, seg.end_s - seg.start_s))}</span><Thumbnail token={token} base={base} asset={a} /><span className="filmname">{i + 1}. {a?.name || seg.media_id}</span>
                                </button>
                            })}</div>}
                            {plan.segments.length === 0 ? <p className="muted pad">Añade un clip desde la biblioteca o carga un borrador.</p> : <div className="segments">{plan.segments.map((s, i) => { const a = vid.find(x => x.id === s.media_id); return <div className="segment" key={i + '-' + s.media_id}><span className="seq">{String(i + 1).padStart(2, '0')}</span><strong>{a?.name || s.media_id}</strong><label>Inicio<input type="number" step=".1" value={s.start_s} min="0" max={a?.meta.duration_s} onChange={e => changeSeg(i, 'start_s', e.target.value)} disabled={actionsDisabled} /></label><label>Fin<input type="number" step=".1" value={s.end_s} min="0" max={a?.meta.duration_s} onChange={e => changeSeg(i, 'end_s', e.target.value)} disabled={actionsDisabled} /></label><button title="Subir" disabled={actionsDisabled || i === 0} onClick={() => move(i, -1)}>↑</button><button title="Bajar" disabled={actionsDisabled || i === plan.segments.length - 1} onClick={() => move(i, 1)}>↓</button><button className="danger" title="Quitar segmento" disabled={actionsDisabled} onClick={() => edit(p => ({ ...p, segments: p.segments.filter((_, j) => i !== j) }))}>×</button></div> })}</div>}
                            <div className="settings"><label>Banda sonora<select disabled={actionsDisabled} value={plan.audio?.media_id || ''} onChange={e => edit(p => ({ ...p, audio: e.target.value ? { media_id: e.target.value, gain: p.audio?.gain ?? .25 } : null }))}><option value="">Sin música adicional</option>{audio.map(a => <option key={a.id} value={a.id}>{a.name}</option>)}</select></label><label>Volumen ({plan.audio ? Math.round(plan.audio.gain * 100) : 0}%)<input type="range" min="0" max="1" step=".05" value={plan.audio?.gain || 0} disabled={!plan.audio || actionsDisabled} onChange={e => edit(p => ({ ...p, audio: { ...p.audio, gain: Number(e.target.value) } }))} /></label><label>Formato<select disabled={actionsDisabled} value={plan.output.preset} onChange={e => edit(p => ({ ...p, output: { ...p.output, preset: e.target.value } }))}>{presetOptions.map(([id, n]) => <option key={id} value={id}>{n}</option>)}</select></label><label>FPS<select disabled={actionsDisabled} value={plan.output.fps} onChange={e => edit(p => ({ ...p, output: { ...p.output, fps: Number(e.target.value) } }))}>{[24, 25, 30].map(n => <option key={n}>{n}</option>)}</select></label></div>
                            <div className="audio-note"><label className="inline-check"><input type="checkbox" checked={plan.preserve_original_audio} disabled={actionsDisabled} onChange={e => edit(p => ({ ...p, preserve_original_audio: e.target.checked }))} /> Conservar audio y voces originales</label><p className="muted small">La música es opcional; se mezcla con el audio original al volumen elegido. Los clips sin audio aportan silencio.</p></div><div className="action-row"><button disabled={actionsDisabled || !plan.segments.length} onClick={() => execute('Validando…', async () => { setValidation(await call(base + '/plans/validate', { method: 'POST', body: plan })); setNotice('Montaje válido.') })}>Validar</button><button className="primary" disabled={actionsDisabled || !plan.segments.length || !!selected} onClick={() => execute('Guardando…', async () => { let p = await call(base + '/plans', { method: 'POST', body: plan }); await refresh(); choosePlan(p) })}>Guardar borrador</button>{selected && <><Pill status={selected.status} /><span className="muted small" title={selected.plan_hash}>Hash {selected.plan_hash.slice(0, 10)}…</span>{selected.status === 'draft' ? <button className="primary" disabled={actionsDisabled} onClick={() => execute('Aprobando…', async () => { if (!window.confirm('¿Apruebas este plan exacto y sus parámetros?')) return; let p = await call(base + '/plans/' + selected.id + '/approve', { method: 'POST', body: { plan_hash: selected.plan_hash } }); setSelected(p); await refresh(); setNotice('Plan aprobado. Ahora puedes exportarlo.') })}>Aprobar plan</button> : <button className="primary" disabled={actionsDisabled} onClick={() => execute('Solicitando exportación…', async () => { await call(base + '/plans/' + selected.id + '/export', { method: 'POST', body: { plan_hash: selected.plan_hash } }); await refresh(); setTab('Exportaciones'); setNotice('Exportación en cola.') })}>Exportar MP4</button>}</>}{validation && <span className="muted small">✓ {validation.width} × {validation.height}, {fsec(validation.duration_s)}</span>}</div>
                        </section>
                        <section className="panel"><div className="panel-head"><h2>Planes guardados</h2><span className="muted">{plans.length}</span></div>{!plans.length ? <p className="muted pad">Todavía no hay planes.</p> : <div className="table-scroll"><table><thead><tr><th>Plan</th><th>Origen</th><th>Duración</th><th>Estado</th><th>Creado</th><th></th></tr></thead><tbody>{plans.map(p => <tr key={p.id}><td className="mono">{p.id.slice(0, 8)}</td><td>{p.source}</td><td>{fsec(p.duration_s)}</td><td><Pill status={p.status} /></td><td>{date(p.created_at)}</td><td><button disabled={actionsDisabled} onClick={() => choosePlan(p)}>Abrir</button></td></tr>)}</tbody></table></div>}</section>
                    </>}
                    {tab === 'Exportaciones' && <><section className="panel"><div className="panel-head"><h2>Exportaciones</h2><span className="muted">Actualización automática</span></div>{jobs.length === 0 ? <p className="pad muted">Crea un vídeo desde la pestaña Montaje.</p> : jobs.map(j => <div className="job" key={j.id}><div><strong>Montaje {j.id.slice(0, 8)}</strong><small>{date(j.created_at)} · Plan {j.plan_id.slice(0, 8)}</small>{j.error && <p className="error-text">{j.error}</p>}{j.result && <p className="muted">{fsec(j.result.duration_s)} · {j.result.width} × {j.result.height} · {fbytes(j.result.size_bytes)}</p>}</div><div className="job-right"><Pill status={j.status} /><progress max="100" value={j.progress} />{j.status === 'succeeded' && <div className="export-actions"><button disabled={actionsDisabled || previewBusy} onClick={() => showResult(j)}>▶ Ver MP4</button><button className="primary" disabled={actionsDisabled} onClick={() => download(j)}>Descargar MP4</button></div>}</div></div>)}</section>{preview?.source === 'export' && <section className="panel result-preview"><div className="panel-head"><h2>Vídeo final</h2><small className="muted">{preview.name}</small></div>{renderPlayer(preview)}</section>}</>}
                    {tab === 'Guion IA' && <section className="panel writing"><div className="panel-head"><h2>Guion y continuidad</h2><span className="muted">Ollama local</span></div><label>Idea y requisitos<textarea rows={5} value={storyPrompt} maxLength={2000} onChange={e => setStoryPrompt(e.target.value)} /></label><button className="primary" disabled={actionsDisabled || !model?.ready || storyPrompt.trim().length < 5} onClick={() => execute('Generando guion…', async () => { let x = await call(base + '/ai/manifest', { method: 'POST', body: { prompt: storyPrompt } }); setStory(x.manifest); await refresh() })}>Generar manifiesto</button>{story && <div className="result"><h2>{story.title}</h2><p>{story.format} · {story.language} · {story.scenes.reduce((n, x) => n + x.duration_s, 0)} s</p><p><strong>Continuidad:</strong> {story.continuity}</p>{story.scenes.map(s => <article key={s.number}><h3>Escena {s.number} · {s.duration_s} s</h3><p><strong>{s.purpose}</strong></p><p>{s.action}</p><p><em>{s.dialogue}</em></p><details><summary>Prompt de escena</summary><p>{s.prompt}</p></details></article>)}</div>}<h3>Manifiestos anteriores</h3>{manifests.map(x => <button className="history" key={x.id} onClick={() => setStory(x.manifest)}>{x.manifest.title} · {date(x.created_at)}</button>)}</section>}
                    {tab === 'Estudio documental' && <section className="panel writing"><div className="panel-head"><h2>Estudio documental</h2><span className="muted">PDF con texto extraíble</span></div><p>Selecciona hasta cinco PDF importados desde la biblioteca. Los resultados son borradores que requieren revisión; no se ejecuta OCR ni se afirma haber leído partes omitidas.</p>{pdf.length === 0 && <p className="muted">Importa PDFs en Montaje.</p>}<div className="select-docs">{pdf.map(a => <label key={a.id}><input type="checkbox" checked={docIds.includes(a.id)} disabled={!docIds.includes(a.id) && docIds.length === 5} onChange={e => setDocIds(x => e.target.checked ? [...x, a.id] : x.filter(i => i !== a.id))} />{a.name}</label>)}</div><label>Título<input value={studyTitle} maxLength={150} onChange={e => setStudyTitle(e.target.value)} /></label><label>Objetivo<textarea rows={4} value={objective} maxLength={1500} onChange={e => setObjective(e.target.value)} /></label><button className="primary" disabled={actionsDisabled || !model?.ready || !docIds.length || !studyTitle.trim() || objective.trim().length < 5} onClick={() => execute('Extrayendo y analizando documentos…', async () => { let x = await call(base + '/ai/study', { method: 'POST', body: { title: studyTitle, objective, media_ids: docIds } }); setStudyResult(x); await refresh() })}>Generar estudio</button>{studyResult && <div className="result"><h2>{studyResult.title}</h2><p>{studyResult.study.summary}</p><h3>Hallazgos</h3>{studyResult.study.findings.map((f, i) => <article key={i}><p>{f.text}</p><small>{f.sources.map(ref => { const s = studyResult.sources.find(x => x.ref === ref); return s ? s.name + ' · p. ' + s.page : ref }).join('; ')}</small></article>)}{[['Contradicciones', 'contradictions'], ['Recomendaciones', 'recommendations'], ['Información ausente', 'missing_information']].map(([n, k]) => <div key={k}><h3>{n}</h3><ul>{studyResult.study[k].map((x, i) => <li key={i}>{x}</li>)}</ul></div>)}<h3>Extracción</h3><ul>{studyResult.extraction.map(x => <li key={x.id}>{x.name}: {x.status}</li>)}</ul></div>}<h3>Estudios anteriores</h3>{studies.map(x => <button className="history" key={x.id} onClick={() => setStudyResult(x)}>{x.title} · {date(x.created_at)}</button>)}</section>}
                    {tab === 'Auditoría' && <section className="panel"><div className="panel-head"><h2>Actividad</h2><button disabled={actionsDisabled} onClick={() => execute('Actualizando…', refresh)}>Actualizar</button></div><div className="table-scroll"><table><thead><tr><th>Fecha</th><th>Actor</th><th>Evento</th><th>Recurso</th></tr></thead><tbody>{audits.map(a => <tr key={a.id}><td>{date(a.created_at)}</td><td>{a.actor}</td><td>{a.event}</td><td className="mono">{a.target_id?.slice(0, 8) || '—'}</td></tr>)}</tbody></table></div></section>}
                </>}
            </main>
        </div>
    </div>
}
createRoot(document.getElementById('root')).render(<App />);
