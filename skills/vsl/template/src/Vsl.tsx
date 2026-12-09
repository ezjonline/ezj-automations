import React from 'react';
import {AbsoluteFill, Audio, Img, Sequence, interpolate, staticFile, useCurrentFrame, Easing} from 'remotion';
import * as L from 'lucide-react';
import {loadFont as loadFigtree} from '@remotion/google-fonts/Figtree';

// A product VSL in eight beats: hook, pain, stat, old way, solution, how it works, proof, CTA.
// Every word on screen comes from props/vsl.json. Timing comes from one voiceover take per scene,
// turned into public/timeline.json by scripts/vsl_prep.py. Look: warm cream ground with soft washes,
// one object dead center, small medium weight type, key words in an inverted box, rack focus blur
// transitions, black punch frames with a glow in your accent color, captions always on.

const {fontFamily: FIG} = loadFigtree('normal', {weights: ['400', '500', '600', '700'], subsets: ['latin']});

const CREAM = '#F1ECE4';
const CARD = 'rgba(251,248,243,0.94)';
const INK = '#2B2B2B';
const SOFT = '#8E8880';
const FAINT = '#C9C2B8';
const LINE = '#E3DDD3';
const NIGHT = '#070605';
const RED = '#E5484D';
const PRE = 9; // frames each scene starts before its audio, for the blur crossfade
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = Easing.bezier(0.22, 1, 0.36, 1);

export type Word = {w: string; s: number; e: number};
export type Scene = {id: string; audio: string; frames: number; words: Word[]};
export type Timeline = {fps: number; frames: number; scenes: Scene[]};
// eslint-disable-next-line @typescript-eslint/no-explicit-any
export type VslProps = {product: string; timeline?: Timeline} & Record<string, any>;

// ---------- brand ----------

const hexRgb = (hex: string) => {
	const h = hex.replace('#', '');
	const n = parseInt(h.length === 3 ? h.split('').map((x) => x + x).join('') : h, 16);
	return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
};
const rgba = (hex: string, a: number) => `rgba(${hexRgb(hex).join(',')},${a})`;
const tint = (hex: string, k: number) => {
	const [r, g, b] = hexRgb(hex);
	const m = (v: number) => Math.round(v + (255 - v) * k);
	return `rgb(${m(r)},${m(g)},${m(b)})`;
};
const brandOf = (c: VslProps) => {
	const b = c.brand ?? {};
	const accent: string = b.accent ?? '#F47C20';
	return {accent, logo: b.logo as string | undefined, mark: (b.mark ?? c.product?.[0] ?? 'V') as string,
		bubble: (b.bubble ?? `linear-gradient(135deg, ${accent} 0%, ${tint(accent, 0.25)} 100%)`) as string};
};
type Brand = ReturnType<typeof brandOf>;

// A lucide icon by name ("CalendarCheck", "BellRing", "Instagram"), with a fallback.
const Icon: React.FC<{name?: string; size?: number; color?: string; style?: React.CSSProperties}> = ({name, size = 20, color, style}) => {
	// eslint-disable-next-line @typescript-eslint/no-explicit-any
	const C = (name && (L as any)[name]) || L.Sparkles;
	return <C size={size} color={color} style={style} />;
};

const Mark: React.FC<{b: Brand; size: number; radius: number}> = ({b, size, radius}) => (
	<div style={{width: size, height: size, borderRadius: radius, background: '#2E2D2B', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0}}>
		{b.logo ? <Img src={staticFile(b.logo)} style={{width: '62%', height: '62%', objectFit: 'contain'}} />
			: <span style={{fontFamily: FIG, fontWeight: 700, fontSize: size * 0.5, color: b.accent}}>{b.mark}</span>}
	</div>
);

// ---------- timing ----------

const norm = (w: string) => w.toLowerCase().replace(/[^a-z0-9']/g, '');
const cue = (words: Word[], token: string | undefined, fallback = 0) => {
	if (!token) return fallback;
	const t = norm(token);
	const hit = words.find((x) => norm(x.w) === t) ?? words.find((x) => norm(x.w).startsWith(t));
	return hit ? hit.s : fallback;
};
const ramp = (f: number, at: number, len = 14) => interpolate(f, [at, at + len], [0, 1], {...clamp, easing: ease});

// Rack focus: in from a heavy blur, a touch small, slightly low.
const focusIn = (f: number, at: number, len = 14, rise = 14): React.CSSProperties => {
	const t = ramp(f, at, len);
	return {opacity: t, filter: `blur(${(1 - t) * 20}px)`, transform: `translateY(${(1 - t) * rise}px) scale(${0.97 + t * 0.03})`};
};
const focusOut = (f: number, at: number, len = 12): React.CSSProperties => {
	const t = ramp(f, at, len);
	return {opacity: 1 - t, filter: `blur(${t * 18}px)`};
};
const merge = (a: React.CSSProperties, b: React.CSSProperties): React.CSSProperties => ({
	...a, ...b,
	opacity: (a.opacity as number ?? 1) * (b.opacity as number ?? 1),
	filter: [a.filter, b.filter].filter(Boolean).join(' ') || undefined,
});

// ---------- grounds ----------

type Wash = [number, number, number, string];
const Ground: React.FC<{f: number; washes: Wash[]}> = ({f, washes}) => (
	<AbsoluteFill style={{background: CREAM, overflow: 'hidden'}}>
		{washes.map(([x, y, r, c], i) => (
			<div key={i} style={{
				position: 'absolute', width: r * 2, height: r * 2, borderRadius: '50%', background: c, filter: 'blur(120px)',
				left: x - r + Math.sin(f / (80 + i * 17)) * 50, top: y - r + Math.cos(f / (95 + i * 13)) * 35,
			}} />
		))}
	</AbsoluteFill>
);

// Dark scenes: true black with an accent glow rising from the bottom edge and a faint second glow
// top right. Plain CSS gradients, never a big blurred blob (that turns into a muddy halo with rings
// once the video is compressed), plus a fine static grain that dithers the gradient so it never bands.
const GRAIN = `url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='256' height='256'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 0.6 0'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>")`;
const Night: React.FC<{f: number; b: Brand}> = ({f, b}) => {
	const drift = 50 + Math.sin(f / 90) * 3;
	const breathe = 1 + Math.sin(f / 70) * 0.025;
	const a = b.accent;
	const core = tint(a, 0.15);
	return (
		<AbsoluteFill style={{background: NIGHT, overflow: 'hidden'}}>
			<AbsoluteFill style={{
				transform: `scale(${breathe})`, transformOrigin: '50% 100%',
				background: `radial-gradient(ellipse 70% 58% at ${drift}% 112%, ${core} 0%, ${rgba(a, 0.78)} 16%, ${rgba(a, 0.42)} 34%, ${rgba(a, 0.16)} 54%, ${rgba(a, 0.04)} 72%, rgba(0,0,0,0) 86%)`,
			}} />
			<AbsoluteFill style={{background: `radial-gradient(ellipse 42% 48% at 94% -10%, ${rgba(a, 0.3)} 0%, ${rgba(a, 0.09)} 48%, rgba(0,0,0,0) 76%)`}} />
			<AbsoluteFill style={{backgroundImage: GRAIN, backgroundSize: '256px 256px', opacity: 0.045}} />
		</AbsoluteFill>
	);
};

// ---------- type ----------

// "{...}" marks the words that sit in an inverted box. reveal: the frame the first word turns charcoal.
const Rich: React.FC<{text: string; dark?: boolean; f?: number; reveal?: number; step?: number; size?: number; weight?: number}> = (
	{text, dark, f = 0, reveal, step = 3, size = 40, weight = 500},
) => {
	const segs: {t: string; hi: boolean}[] = [];
	text.replace(/\{([^}]*)\}|([^{}]+)/g, (_m, a, b) => { segs.push({t: a ?? b, hi: a !== undefined}); return ''; });
	let k = 0;
	const dim = dark ? 'rgba(244,239,231,0.28)' : FAINT;
	const word = (w: string) => {
		const i = k++;
		const on = reveal === undefined || f >= reveal + i * step;
		return <span key={i} style={{color: on ? undefined : dim}}>{w}</span>;
	};
	return (
		<span style={{fontFamily: FIG, fontSize: size, fontWeight: weight, letterSpacing: '-0.015em', color: dark ? '#F4EFE7' : INK, lineHeight: 1.35}}>
			{segs.map((s, si) => {
				const ws = s.t.split(/(\s+)/).map((w) => (/^\s+$/.test(w) || w === '' ? w : word(w)));
				if (!s.hi) return <React.Fragment key={si}>{ws}</React.Fragment>;
				return (
					<span key={si} style={{
						background: dark ? '#F4EFE7' : '#2E2D2B', color: dark ? '#141210' : '#FBF8F3',
						borderRadius: 7, padding: '1px 10px', margin: '0 2px', boxDecorationBreak: 'clone', WebkitBoxDecorationBreak: 'clone',
					}}>{ws}</span>
				);
			})}
		</span>
	);
};

// ---------- captions ----------

const phrases = (words: Word[]) => {
	const out: Word[][] = [];
	let cur: Word[] = [];
	words.forEach((w, i) => {
		cur.push(w);
		if (/[.,?!]$/.test(w.w) || cur.length >= 6 || i === words.length - 1) { out.push(cur); cur = []; }
	});
	return out;
};

const Captions: React.FC<{words: Word[]; f: number}> = ({words, f}) => {
	const ps = phrases(words);
	let idx = -1;
	ps.forEach((p, i) => { if (f >= p[0].s - 2) idx = i; });
	if (idx < 0) return null;
	const p = ps[idx];
	return (
		<div style={{position: 'absolute', left: 0, right: 0, bottom: 58, display: 'flex', justifyContent: 'center'}}>
			<div style={{
				display: 'flex', gap: 8, padding: '7px 16px', borderRadius: 11, background: 'rgba(46,45,43,0.90)',
				fontFamily: FIG, fontSize: 29, fontWeight: 700, letterSpacing: '-0.01em',
			}}>
				{p.map((w, i) => <span key={i} style={{color: f >= w.s ? '#fff' : 'rgba(255,255,255,0.32)'}}>{w.w}</span>)}
			</div>
		</div>
	);
};

// ---------- objects ----------

const Window: React.FC<{url: string; title: React.ReactNode; chip?: React.ReactNode; w?: number; h?: number; children: React.ReactNode}> = (
	{url, title, chip, w = 1040, h = 640, children},
) => (
	<div style={{
		position: 'absolute', left: 960 - w / 2, top: 500 - h / 2 - 20, width: w, height: h, borderRadius: 18, background: CARD,
		border: '1px solid rgba(0,0,0,0.06)', boxShadow: '0 40px 100px rgba(60,45,30,0.14), 0 2px 6px rgba(0,0,0,0.04)', fontFamily: FIG,
	}}>
		<div style={{height: 40, display: 'flex', alignItems: 'center', padding: '0 16px', gap: 8, position: 'relative'}}>
			{['#FF5F57', '#FEBC2E', '#28C840'].map((c) => <div key={c} style={{width: 12, height: 12, borderRadius: 6, background: c}} />)}
			<div style={{position: 'absolute', left: 0, right: 0, textAlign: 'center', fontSize: 14, color: SOFT}}>{url}</div>
		</div>
		<div style={{padding: '8px 40px 0', position: 'relative'}}>
			<div style={{fontSize: 30, fontWeight: 500, color: INK, letterSpacing: '-0.02em'}}>{title}</div>
			<div style={{width: 420, height: 2, background: LINE, marginTop: 12}} />
			{chip ? <div style={{position: 'absolute', right: 32, top: 8}}>{chip}</div> : null}
		</div>
		<div style={{position: 'absolute', left: 28, right: 28, top: 118, bottom: 28}}>{children}</div>
	</div>
);

const Chip: React.FC<{children: React.ReactNode; dark?: boolean}> = ({children, dark = true}) => (
	<div style={{
		display: 'inline-flex', alignItems: 'center', gap: 8, padding: '6px 14px', borderRadius: 20, fontFamily: FIG, fontSize: 17, fontWeight: 600,
		background: dark ? '#2E2D2B' : 'rgba(0,0,0,0.05)', color: dark ? '#FBF8F3' : SOFT,
	}}>{children}</div>
);

// The panel inside a window. A black statement panel fades over the content when `at` arrives.
const Panel: React.FC<{f: number; at: number; text: string; chip?: string; children: React.ReactNode}> = ({f, at, text, chip, children}) => {
	const t = ramp(f, at, 14);
	return (
		<div style={{position: 'absolute', inset: 0, borderRadius: 14, overflow: 'hidden'}}>
			<div style={{position: 'absolute', inset: 0, filter: `blur(${t * 14}px)`, opacity: 1 - t * 0.6}}>{children}</div>
			<div style={{
				position: 'absolute', inset: 0, background: '#151412', borderRadius: 14, opacity: t, filter: `blur(${(1 - t) * 12}px)`,
				display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 60, textAlign: 'center',
			}}>
				<Rich text={text} dark size={46} f={f} reveal={at + 4} step={4} />
				{chip ? <div style={{position: 'absolute', top: 18, right: 18}}><Chip dark={false}><span style={{color: '#E9E3DA'}}>{chip}</span></Chip></div> : null}
			</div>
		</div>
	);
};

const Avatar: React.FC<{name: string; size?: number}> = ({name, size = 44}) => {
	const hues = [24, 200, 280, 140, 330, 50];
	const h = hues[name.length % hues.length];
	return (
		<div style={{
			width: size, height: size, borderRadius: '50%', flexShrink: 0, background: `linear-gradient(135deg, hsl(${h},55%,70%), hsl(${h + 30},50%,55%))`,
			display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#fff', fontWeight: 700, fontSize: size * 0.42, fontFamily: FIG,
		}}>{(name[0] ?? '?').toUpperCase()}</div>
	);
};

// "them" is the customer (left, grey), "you" is the product or business (right, accent).
const Bubble: React.FC<{from: string; text: string; b: Brand; style?: React.CSSProperties; size?: number}> = ({from, text, b, style, size = 22}) => {
	const you = from === 'you' || from === 'bot';
	return (
		<div style={{display: 'flex', justifyContent: you ? 'flex-end' : 'flex-start', ...style}}>
			<div style={{
				maxWidth: '72%', padding: '12px 18px', borderRadius: 22, fontFamily: FIG, fontSize: size, lineHeight: 1.3,
				background: you ? b.bubble : '#EAE5DD', color: you ? '#fff' : INK,
			}}>{text}</div>
		</div>
	);
};

// Friendly robot avatar for an AI product: charcoal head, cream face plate, accent antenna, blinking eyes.
const Robot: React.FC<{f: number; b: Brand; size?: number}> = ({f, b, size = 150}) => {
	const blink = f % 96 > 90 ? 0.15 : 1;
	const bob = Math.sin(f / 22) * 3;
	return (
		<div style={{width: size, height: size, borderRadius: size / 2, background: `linear-gradient(160deg, ${tint(b.accent, 0.82)}, ${tint(b.accent, 0.55)})`, boxShadow: `0 24px 60px ${rgba(b.accent, 0.22)}`, position: 'relative', overflow: 'hidden'}}>
			<svg viewBox="0 0 100 100" width={size} height={size} style={{transform: `translateY(${bob}px)`}}>
				<line x1="50" y1="14" x2="50" y2="26" stroke={INK} strokeWidth="3" strokeLinecap="round" />
				<circle cx="50" cy="12" r="5" fill={b.accent} />
				<rect x="18" y="44" width="8" height="18" rx="4" fill={INK} />
				<rect x="74" y="44" width="8" height="18" rx="4" fill={INK} />
				<rect x="24" y="26" width="52" height="46" rx="16" fill={INK} />
				<rect x="30" y="33" width="40" height="30" rx="11" fill="#F6F0E6" />
				<ellipse cx="42" cy="45" rx="4.2" ry={5 * blink} fill={INK} />
				<ellipse cx="58" cy="45" rx="4.2" ry={5 * blink} fill={INK} />
				<path d="M42 54 Q50 60 58 54" stroke={INK} strokeWidth="3" fill="none" strokeLinecap="round" />
				<rect x="30" y="76" width="40" height="30" rx="12" fill={INK} />
				<circle cx="50" cy="88" r="4" fill={b.accent} />
			</svg>
		</div>
	);
};

const Face: React.FC<{f: number; b: Brand; kind?: string; size: number}> = ({f, b, kind, size}) =>
	kind === 'robot' ? <Robot f={f} b={b} size={size} /> : <Mark b={b} size={size} radius={size * 0.24} />;

// ---------- scenes ----------

type SP = {f: number; words: Word[]; frames: number; c: VslProps; b: Brand};

// 1. Hook: a list of things piling up (messages, tickets, orders, missed calls), then the statement.
const Hook: React.FC<SP> = ({f, words, c}) => {
	const h = c.hook;
	const at = cue(words, h.panel.word, 40);
	const count = Math.min(h.items.length, Math.max(1, Math.floor((f + 6) / 6)));
	return (
		<div style={focusIn(f, -PRE, 16)}>
			<Window url={h.window} title={h.title} chip={<Chip><span style={{width: 8, height: 8, borderRadius: 4, background: RED}} />{count} {h.counter ?? 'new'}</Chip>}>
				<Panel f={f} at={at} text={h.panel.text}>
					<div style={{display: 'flex', flexDirection: 'column', gap: 4, padding: '4px 12px'}}>
						{h.items.map((m: {name: string; text: string; t: string}, i: number) => (
							<div key={i} style={{display: 'flex', alignItems: 'center', gap: 16, padding: '7px 0', ...focusIn(f, i * 5 - 4, 12, 8)}}>
								<Avatar name={m.name} />
								<div style={{flex: 1}}>
									<div style={{fontSize: 20, fontWeight: 600, color: INK}}>{m.name}</div>
									<div style={{fontSize: 18, color: SOFT}}>{m.text} · {m.t}</div>
								</div>
								<div style={{width: 10, height: 10, borderRadius: 5, background: '#3797F0'}} />
							</div>
						))}
					</div>
				</Panel>
			</Window>
		</div>
	);
};

// 2. Pain: one customer's messages, then the clock running, then the cost.
const Pain: React.FC<SP> = ({f, words, c, b}) => {
	const p = c.pain;
	const at = cue(words, p.panel.word, 230);
	let seen = '';
	(p.waits ?? []).forEach((w: {word: string; label: string}) => { if (f >= cue(words, w.word, 9999)) seen = w.label; });
	return (
		<Window url={p.window} title={p.who} chip={seen ? <Chip><L.Clock size={16} />{seen}</Chip> : undefined}>
			<Panel f={f} at={at} text={p.panel.text}>
				<div style={{display: 'flex', flexDirection: 'column', gap: 12, padding: '14px 20px'}}>
					{p.messages.map((m: {text: string; word: string; from?: string}, i: number) => (
						<Bubble key={i} b={b} from={m.from ?? 'them'} text={m.text} style={focusIn(f, cue(words, m.word, 20 + i * 40) - 4, 12, 8)} />
					))}
					{p.status ? <div style={{fontSize: 16, color: SOFT, paddingLeft: 6, ...focusIn(f, cue(words, p.status.word, 120), 10, 0)}}>{p.status.text}</div> : null}
				</div>
			</Panel>
		</Window>
	);
};

// 3. Stat: a scrolling log of the problem, then one big number on black.
const Stat: React.FC<SP> = ({f, words, c}) => {
	const s = c.stat;
	const at = cue(words, s.word, 50);
	const listOut = ramp(f, at - 6, 14);
	const scroll = f * 1.6;
	return (
		<>
			<div style={{position: 'absolute', left: 300, right: 300, top: 120, fontFamily: FIG, opacity: 1 - listOut * 0.94, filter: `blur(${listOut * 10}px)`, ...focusIn(f, -PRE, 14)}}>
				<div style={{fontSize: 15, color: 'rgba(244,239,231,0.45)', fontFamily: 'monospace'}}>{s.file ?? 'log.txt'}</div>
				<div style={{fontSize: 40, fontWeight: 600, color: '#F4EFE7', letterSpacing: '-0.02em', marginTop: 6}}>{s.title}</div>
				<div style={{fontSize: 17, color: 'rgba(244,239,231,0.5)', marginTop: 4}}>{s.sub}</div>
				<div style={{height: 520, overflow: 'hidden', marginTop: 30, maskImage: 'linear-gradient(180deg, transparent, #000 15%, #000 80%, transparent)'}}>
					<div style={{transform: `translateY(${-scroll}px)`}}>
						{[...s.list, ...s.list].map(([n, t]: [string, string], i: number) => {
							const glint = Math.abs(((i * 37 + Math.floor(f / 4)) % 23) - 11) < 1;
							return (
								<div key={i} style={{display: 'flex', justifyContent: 'space-between', padding: '9px 0', fontSize: 22, color: glint ? '#FFD9A8' : 'rgba(244,239,231,0.62)', borderBottom: '1px solid rgba(255,255,255,0.05)'}}>
									<span>{n}</span><span>{t}</span>
								</div>
							);
						})}
					</div>
				</div>
			</div>
			<BigNumber f={f} at={at} value={s.value} label={s.label} label2={s.label2} />
			{s.source ? <div style={{position: 'absolute', left: 0, right: 0, top: 860, textAlign: 'center', fontFamily: FIG, fontSize: 15, color: 'rgba(244,239,231,0.35)', ...focusIn(f, at + 24, 14, 0)}}>{s.source}</div> : null}
		</>
	);
};

const BigNumber: React.FC<{f: number; at: number; value: string; label: string; label2?: string; hot?: boolean; top?: number; b?: Brand}> = (
	{f, at, value, label, label2, hot, top = 250, b},
) => (
	<div style={{position: 'absolute', left: 0, right: 0, top, textAlign: 'center', fontFamily: FIG, ...focusIn(f, at - 4, 16, 0)}}>
		<div style={{fontSize: 250, fontWeight: 600, letterSpacing: '-0.05em', lineHeight: 1, color: hot && b ? tint(b.accent, 0.35) : '#FBF7F0', textShadow: `0 0 70px ${rgba(b?.accent ?? '#F47C20', 0.55)}`}}>{value}</div>
		<div style={{fontSize: 52, fontWeight: 500, color: '#F4EFE7', marginTop: 10, letterSpacing: '-0.02em'}}>{label}</div>
		{label2 ? <div style={{fontSize: 30, fontWeight: 500, color: 'rgba(244,239,231,0.6)', marginTop: 8, ...focusIn(f, at + 18, 14, 6)}}>{label2}</div> : null}
	</div>
);

// 4. Old way: the usual fix, and every way it lets them down.
const OldWay: React.FC<SP> = ({f, words, c}) => {
	const s = c.oldway;
	return (
		<div style={focusIn(f, -PRE, 16)}>
			<Window url={`${s.path}/${s.file}`} w={1000} h={470} chip={s.chip ? <Chip>{s.chip}</Chip> : undefined}
				title={<>{s.path} <span style={{color: SOFT, fontWeight: 400}}>/ {s.file}</span></>}>
				<div style={{display: 'flex', flexDirection: 'column', gap: 18, padding: '10px 14px'}}>
					{s.rows.map((r: {word: string; label: string; text: string}, i: number) => {
						const at = cue(words, r.word, 30 + i * 40);
						return (
							<div key={i} style={{display: 'flex', alignItems: 'center', gap: 34, ...focusIn(f, at - 3, 12, 6)}}>
								<div style={{width: 110, fontSize: 15, letterSpacing: '0.12em', color: SOFT, fontWeight: 600}}>{r.label}</div>
								<div style={{flex: 1, fontSize: 32, fontWeight: 500, color: INK, letterSpacing: '-0.015em'}}>{r.text}</div>
								<div style={{width: 30, height: 30, borderRadius: 15, background: 'rgba(229,72,77,0.12)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
									<L.X size={18} color={RED} strokeWidth={3} />
								</div>
							</div>
						);
					})}
				</div>
			</Window>
		</div>
	);
};

// 5. Solution: the product, what it is built on, and it doing the job once.
const Solution: React.FC<SP> = ({f, words, c, b}) => {
	const s = c.solution;
	const comp = s.composer;
	const typeAt = cue(words, comp.word, 120);
	const lastChip = s.chips.length ? cue(words, s.chips[s.chips.length - 1].word, 60) + 14 : 60;
	const boxAt = Math.min(typeAt - 30, lastChip);
	const panelAt = cue(words, s.panel?.word, 99999);
	const chars = Math.floor(interpolate(f, [typeAt, typeAt + 40], [0, comp.text.length], clamp));
	const sent = f >= typeAt + 46;
	const out = focusOut(f, panelAt - 4, 12);
	const [first, ...rest] = String(s.title).split(' ');
	return (
		<>
			<div style={merge(focusIn(f, -PRE, 16), out)}>
				<div style={{position: 'absolute', left: 0, right: 0, top: 112, display: 'flex', justifyContent: 'center', ...focusIn(f, 0, 18, 18)}}>
					<div style={{position: 'relative'}}>
						<Face f={f} b={b} kind={s.avatar} size={150} />
						<div style={{position: 'absolute', right: 8, bottom: 10, width: 26, height: 26, borderRadius: 13, background: '#28C840', border: `5px solid ${CREAM}`}} />
					</div>
				</div>
				<div style={{position: 'absolute', left: 0, right: 0, top: 290, textAlign: 'center', fontFamily: FIG, fontSize: 34, fontWeight: 500, color: SOFT}}>
					<span style={{color: INK}}>{first}</span> {rest.join(' ')}
				</div>
				<div style={{position: 'absolute', left: 0, right: 0, top: 360, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 16}}>
					{s.chips.map((x: {word: string; label: string}, i: number) => (
						<React.Fragment key={i}>
							{i > 0 ? <span style={{color: SOFT, fontSize: 26, ...focusIn(f, cue(words, x.word, 30) - 4, 10, 0)}}>→</span> : null}
							<div style={focusIn(f, cue(words, x.word, 30 + i * 20) - 3, 12, 6)}>
								<Chip><span style={{fontSize: 22, padding: '2px 4px'}}>{x.label}</span></Chip>
							</div>
						</React.Fragment>
					))}
				</div>
				<div style={{
					position: 'absolute', left: 960 - 440, top: 470, width: 880, borderRadius: 22, background: CARD, padding: '22px 26px',
					border: '1px solid rgba(0,0,0,0.06)', boxShadow: '0 30px 80px rgba(60,45,30,0.13)', fontFamily: FIG, ...focusIn(f, boxAt, 14, 10),
				}}>
					<div style={{display: 'flex', alignItems: 'center', gap: 10, fontSize: 16, color: SOFT}}>
						<Face f={f} b={b} kind={s.avatar} size={30} />
						{comp.to ? <span style={{background: rgba(b.accent, 0.12), color: b.accent, borderRadius: 6, padding: '2px 8px', fontWeight: 600}}>{comp.to}</span> : null}{comp.meta}
					</div>
					<div style={{fontSize: 26, color: INK, marginTop: 14, minHeight: 72, lineHeight: 1.35}}>
						{f < typeAt ? <span style={{color: FAINT}}>{comp.placeholder ?? 'Working on it...'}</span> : null}{comp.text.slice(0, chars)}{chars < comp.text.length && f >= typeAt ? <span style={{opacity: Math.floor(f / 8) % 2 ? 1 : 0, color: b.accent}}>|</span> : null}
					</div>
					<div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 10}}>
						<div style={{display: 'flex', gap: 14, color: FAINT}}><L.Plus size={20} /><L.Image size={20} /></div>
						<div style={{display: 'flex', alignItems: 'center', gap: 12}}>
							{sent && comp.sent ? <div style={focusIn(f, typeAt + 46, 10, 0)}><Chip><L.Check size={15} />{comp.sent}</Chip></div> : null}
							<div style={{width: 36, height: 36, borderRadius: 10, background: b.accent, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${sent && f < typeAt + 52 ? 0.9 : 1})`}}>
								<L.ArrowUp size={20} color="#fff" strokeWidth={2.6} />
							</div>
						</div>
					</div>
				</div>
			</div>
			{s.panel ? (
				<div style={focusIn(f, panelAt - 2, 16, 0)}>
					<div style={{
						position: 'absolute', left: 960 - 470, top: 230, width: 940, height: 470, borderRadius: 18, background: '#151412',
						display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 40px 100px rgba(0,0,0,0.25)',
					}}>
						<Rich text={s.panel.text} dark size={54} f={f} reveal={panelAt} step={5} />
						{s.panel.chip ? <div style={{position: 'absolute', top: 18, right: 18}}><Chip dark={false}><span style={{color: '#E9E3DA'}}>{s.panel.chip}</span></Chip></div> : null}
					</div>
				</div>
			) : null}
		</>
	);
};

// Deterministic waveform bars for the timeline.
const BARS = Array.from({length: 150}, (_, i) => {
	const v = Math.abs(Math.sin(i * 1.7) * Math.cos(i * 0.37) + Math.sin(i * 0.11) * 0.4);
	return 0.12 + Math.min(v, 1) * 0.88;
});

type Show =
	| {type: 'message'; meta?: string; from?: string; text: string}
	| {type: 'chat'; messages: [string, string][]}
	| {type: 'card'; icon?: string; title: string; sub?: string}
	| {type: 'ping'; icon?: string; title: string; text?: string};

// 6. How it works: an edit timeline, one node per step, a preview card showing the active step.
const How: React.FC<SP> = ({f, words, frames, c, b}) => {
	const h = c.how;
	const steps = h.steps.map((s: {word: string; line: string; node: string; show: Show}, i: number) => ({...s, at: cue(words, s.word, 40 + i * 80)}));
	let a = -1;
	steps.forEach((s: {at: number}, i: number) => { if (f >= s.at - 4) a = i; });
	const play = interpolate(f, [0, frames - 6], [0, 1], clamp);
	const tlL = 300;
	const tlW = 1320;
	const node = (i: number) => tlL + 60 + i * ((tlW - 120) / Math.max(steps.length - 1, 1));
	const preview = (s: Show, at: number) => {
		if (s.type === 'message') return (
			<div style={{padding: 26}}>
				{s.meta ? <div style={{fontSize: 16, color: SOFT}}>{s.meta}</div> : null}
				<Bubble b={b} from={s.from ?? 'them'} text={s.text} style={{marginTop: 16}} size={26} />
			</div>
		);
		if (s.type === 'chat') return (
			<div style={{padding: 26, display: 'flex', flexDirection: 'column', gap: 12}}>
				{s.messages.map(([from, text], i) => (
					<Bubble key={i} b={b} from={from} text={text} size={21} style={i ? focusIn(f, at + 10 * i, 10, 6) : undefined} />
				))}
			</div>
		);
		if (s.type === 'card') return (
			<div style={{padding: 26, display: 'flex', justifyContent: 'center'}}>
				<div style={{width: 320, borderRadius: 18, overflow: 'hidden', border: `1px solid ${LINE}`, background: '#fff'}}>
					<div style={{height: 84, background: `linear-gradient(135deg, ${b.accent}, ${tint(b.accent, 0.3)})`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
						<Icon name={s.icon ?? 'CalendarCheck'} size={40} color="#fff" />
					</div>
					<div style={{padding: '12px 16px'}}>
						<div style={{fontSize: 21, fontWeight: 600, color: INK}}>{s.title}</div>
						{s.sub ? <div style={{fontSize: 16, color: SOFT}}>{s.sub}</div> : null}
					</div>
				</div>
			</div>
		);
		return (
			<div style={{padding: 26, display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100%'}}>
				<div style={{display: 'flex', alignItems: 'center', gap: 16, background: '#fff', borderRadius: 18, padding: '16px 22px', border: `1px solid ${LINE}`, boxShadow: '0 10px 30px rgba(0,0,0,0.08)'}}>
					<div style={{width: 46, height: 46, borderRadius: 12, background: '#2E2D2B', display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Icon name={s.icon ?? 'BellRing'} size={24} color="#fff" /></div>
					<div><div style={{fontSize: 20, fontWeight: 700, color: INK}}>{s.title}</div>{s.text ? <div style={{fontSize: 17, color: SOFT}}>{s.text}</div> : null}</div>
				</div>
			</div>
		);
	};
	return (
		<div style={focusIn(f, -PRE, 16)}>
			<div style={{position: 'absolute', left: 0, right: 0, top: 92, textAlign: 'center'}}>
				{a < 0 ? <div style={focusIn(f, -PRE, 14, 6)}><Rich text={h.intro ?? "Here's {how it works.}"} dark size={40} /></div> : null}
				{steps.map((s: {line: string; at: number}, i: number) => i === a ? (
					<div key={i} style={focusIn(f, s.at - 4, 10, 6)}><Rich text={s.line} dark size={40} /></div>
				) : null)}
			</div>
			<div style={{
				position: 'absolute', left: 960 - 330, top: 200, width: 660, height: 330, borderRadius: 16, background: '#F4EFE7',
				boxShadow: `0 0 80px ${rgba(b.accent, 0.18)}`, overflow: 'hidden', fontFamily: FIG,
			}}>
				{a < 0 ? (
					<div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 12, ...focusIn(f, 0, 14, 0)}}>
						<Mark b={b} size={40} radius={10} />
						<span style={{fontSize: 30, fontWeight: 500, color: INK, letterSpacing: '-0.02em'}}>{c.product}</span>
						<Chip><span style={{width: 8, height: 8, borderRadius: 4, background: '#28C840'}} />live</Chip>
					</div>
				) : null}
				{steps.map((s: {at: number; show: Show}, i: number) => i === a ? <div key={i} style={{position: 'absolute', inset: 0, ...focusIn(f, s.at - 4, 12, 0)}}>{preview(s.show, s.at)}</div> : null)}
			</div>
			<div style={{position: 'absolute', left: tlL, top: 640, width: tlW, height: 1, background: 'rgba(244,239,231,0.25)'}} />
			{steps.map((s: {node: string; at: number}, i: number) => {
				const on = i === a;
				const done = f >= s.at - 4;
				return (
					<div key={i} style={{
						position: 'absolute', left: node(i) - 80, top: 612, width: 160, height: 56, borderRadius: 8, fontFamily: FIG,
						background: done ? '#F4EFE7' : 'rgba(244,239,231,0.25)', outline: on ? '2px solid #fff' : 'none', outlineOffset: 3,
						display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 19, fontWeight: 600, color: done ? '#1A1816' : 'rgba(244,239,231,0.6)',
						boxShadow: on ? `0 0 30px ${rgba(b.accent, 0.35)}` : 'none',
					}}>{s.node}</div>
				);
			})}
			<div style={{position: 'absolute', left: tlL, top: 700, width: tlW, height: 70, display: 'flex', alignItems: 'center', gap: 3}}>
				{BARS.map((v, i) => {
					const x = i / BARS.length;
					return <div key={i} style={{flex: 1, height: `${v * 100}%`, borderRadius: 2, background: x <= play ? 'rgba(244,239,231,0.85)' : 'rgba(244,239,231,0.22)'}} />;
				})}
			</div>
			<div style={{position: 'absolute', left: tlL + play * tlW, top: 596, width: 2, height: 190, background: '#fff', boxShadow: '0 0 12px rgba(255,255,255,0.7)'}} />
		</div>
	);
};

// 7. Proof: real numbers, one at a time, the last one in the accent color.
const Proof: React.FC<SP> = ({f, words, c, b}) => {
	const p = c.proof;
	const ats = p.stats.map((s: {word: string}, i: number) => cue(words, s.word, 20 + i * 60) - (i === 0 ? 10 : 2));
	return (
		<>
			{p.label ? (
				<div style={{position: 'absolute', left: 0, right: 0, top: 170, textAlign: 'center', fontFamily: FIG, fontSize: 24, fontWeight: 500, color: 'rgba(244,239,231,0.6)', ...focusIn(f, -PRE, 14, 0)}}>
					{p.icon ? <Icon name={p.icon} size={22} style={{verticalAlign: '-4px', marginRight: 10}} /> : null}{p.label}
				</div>
			) : null}
			{p.stats.map((s: {value: string; label: string}, i: number) => {
				const at = ats[i];
				const end = i < p.stats.length - 1 ? ats[i + 1] - 6 : 99999;
				if (f < at - 2 || f > end + 14) return null;
				return (
					<div key={i} style={focusOut(f, end, 12)}>
						<BigNumber f={f} at={at + 4} value={s.value} label={s.label} hot={i === p.stats.length - 1} top={280} b={b} />
					</div>
				);
			})}
		</>
	);
};

// 8. CTA: the name lands big, shrinks up into a label, the offer line reveals, then the button.
const Cta: React.FC<SP> = ({f, words, c, b}) => {
	const k = c.cta;
	const lineAt = Math.max(cue(words, k.lineWord, 10), 8);
	const btnAt = cue(words, k.buttonWord, 140);
	const up = ramp(f, lineAt - 4, 18);
	const s = interpolate(up, [0, 1], [96, 34]);
	return (
		<>
			<div style={{
				position: 'absolute', left: 0, right: 0, top: interpolate(up, [0, 1], [420, 290]), display: 'flex', justifyContent: 'center', alignItems: 'center',
				gap: interpolate(up, [0, 1], [22, 10]), fontFamily: FIG, ...focusIn(f, -PRE, 18, 0),
			}}>
				<Mark b={b} size={s} radius={interpolate(up, [0, 1], [22, 8])} />
				<div style={{fontSize: interpolate(up, [0, 1], [96, 28]), fontWeight: 500, color: INK, letterSpacing: '-0.03em'}}>
					{k.name ?? c.product}{k.by ? <span style={{fontSize: interpolate(up, [0, 1], [0, 26]), color: SOFT, opacity: up}}> {k.by}</span> : null}
				</div>
			</div>
			<div style={{position: 'absolute', left: 0, right: 0, top: 380, textAlign: 'center', opacity: up}}>
				<Rich text={k.line} size={54} f={f} reveal={lineAt} step={6} />
			</div>
			<div style={{position: 'absolute', left: 0, right: 0, top: 520, display: 'flex', justifyContent: 'center', ...focusIn(f, btnAt - 2, 14, 8)}}>
				<div style={{
					display: 'flex', alignItems: 'center', gap: 14, padding: '18px 40px', borderRadius: 16, background: '#2E2D2B', color: '#FBF8F3',
					fontFamily: FIG, fontSize: 38, fontWeight: 600, letterSpacing: '-0.015em',
				}}>{k.button}<span style={{width: 34, height: 34, borderRadius: 9, background: b.accent, display: 'inline-flex', alignItems: 'center', justifyContent: 'center'}}><L.ArrowRight size={22} color="#fff" /></span></div>
			</div>
			{k.url ? <div style={{position: 'absolute', left: 0, right: 0, top: 640, textAlign: 'center', fontFamily: FIG, fontSize: 22, color: SOFT, ...focusIn(f, btnAt + 10, 14, 0)}}>{k.url}</div> : null}
		</>
	);
};

// Wash palettes per light scene (x, y, radius, color).
const LILAC: Wash[] = [[420, 760, 380, 'rgba(160,160,230,0.55)'], [1620, 860, 300, 'rgba(214,150,190,0.45)'], [1500, 160, 260, 'rgba(255,214,170,0.35)']];
const GOLD: Wash[] = [[1650, 260, 360, 'rgba(240,200,130,0.55)'], [300, 880, 320, 'rgba(200,205,215,0.5)'], [1000, 1080, 260, 'rgba(255,190,150,0.35)']];
const SAGE: Wash[] = [[250, 520, 380, 'rgba(160,185,140,0.55)'], [1700, 900, 320, 'rgba(235,205,140,0.5)'], [1300, 100, 240, 'rgba(210,210,200,0.4)']];
const PEACH: Wash[] = [[1650, 820, 380, 'rgba(255,190,140,0.5)'], [300, 200, 320, 'rgba(180,185,235,0.45)'], [900, 1100, 260, 'rgba(230,200,180,0.4)']];
const PLAIN: Wash[] = [[1500, 300, 420, 'rgba(240,215,180,0.35)'], [400, 900, 380, 'rgba(225,215,200,0.4)']];

// Scene order is fixed: timeline scene 01 is the hook, 08 is the CTA.
const SCENES: {C: React.FC<SP>; dark?: boolean; washes?: Wash[]}[] = [
	{C: Hook, washes: LILAC}, {C: Pain, washes: GOLD}, {C: Stat, dark: true}, {C: OldWay, washes: SAGE},
	{C: Solution, washes: PEACH}, {C: How, dark: true}, {C: Proof, dark: true}, {C: Cta, washes: PLAIN},
];

const SceneFrame: React.FC<{scene: Scene; i: number; c: VslProps; pre: number}> = ({scene, i, c, pre}) => {
	const f = useCurrentFrame() - pre;
	const {C, dark, washes} = SCENES[i] ?? SCENES[SCENES.length - 1];
	const b = brandOf(c);
	const enter = ramp(f, -pre, pre + 2);
	return (
		<AbsoluteFill style={{opacity: pre ? enter : 1, filter: pre ? `blur(${(1 - enter) * 16}px)` : undefined}}>
			{dark ? <Night f={f} b={b} /> : <Ground f={f} washes={washes ?? PLAIN} />}
			<AbsoluteFill><C f={f} words={scene.words} frames={scene.frames} c={c} b={b} /></AbsoluteFill>
			<Captions words={scene.words} f={f} />
		</AbsoluteFill>
	);
};

export const Vsl: React.FC<VslProps> = (props) => {
	const t = props.timeline;
	if (!t) return <AbsoluteFill style={{background: CREAM}} />;
	let from = 0;
	return (
		<AbsoluteFill style={{background: CREAM}}>
			{t.scenes.map((s, i) => {
				const at = from;
				from += s.frames;
				const pre = i === 0 ? 0 : PRE;
				return (
					<React.Fragment key={s.id}>
						<Sequence from={at - pre} durationInFrames={s.frames + pre + (i === t.scenes.length - 1 ? 0 : PRE)}>
							<SceneFrame scene={s} i={i} c={props} pre={pre} />
						</Sequence>
						<Sequence from={at} durationInFrames={s.frames}>
							<Audio src={staticFile(s.audio)} />
						</Sequence>
					</React.Fragment>
				);
			})}
		</AbsoluteFill>
	);
};

export const vslMetadata = async ({props}: {props: VslProps}) => {
	const timeline: Timeline = await fetch(staticFile('timeline.json')).then((r) => r.json());
	return {durationInFrames: timeline.frames, props: {...props, timeline}};
};
