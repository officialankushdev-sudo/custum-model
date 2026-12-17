import type {CSSProperties, ReactNode} from 'react';
import {
  AbsoluteFill,
  Easing,
  OffthreadVideo,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
} from 'remotion';
import {FPS, captionsHidden, chunks, f, headlines, inserts, zooms} from './content';
import type {Insert} from './content';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

// 0→1 entrance that starts at absolute/sequence frame `start`.
function enter(frame: number, start: number, duration = 8) {
  return interpolate(frame, [start, start + duration], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
}

// Rise + blur-in, the skill's word-reveal recipe.
function Rise({frame, at, children, className, style}: {
  frame: number; at: number; children: ReactNode; className?: string; style?: CSSProperties;
}) {
  const p = enter(frame, at, 7);
  return (
    <div className={className} style={{
      ...style,
      opacity: p,
      transform: `translateY(${(1 - p) * 22}px) ${style?.transform ?? ''}`,
      filter: `blur(${(1 - p) * 6}px)`,
    }}>{children}</div>
  );
}

// ── Base layer: the talking-head take with punch-in cuts ──────────────────
function Footage() {
  const t = useCurrentFrame() / FPS;
  const zoom = [...zooms].reverse().find((z) => t >= z.at)?.scale ?? 1;
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      <OffthreadVideo
        src={staticFile('footage.mp4')}
        style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${zoom})`, transformOrigin: '50% 40%'}}
      />
      <div className="vignette" />
    </AbsoluteFill>
  );
}

// ── Ceiling headlines ─────────────────────────────────────────────────────
function RaceCard({frame}: {frame: number}) {
  const lead = interpolate(frame, [f(24.4), f(28.7)], [12, 88], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const slowA = interpolate(frame, [f(24.4), f(28.7)], [12, 46], clamp);
  const slowB = interpolate(frame, [f(24.4), f(28.7)], [12, 34], clamp);
  return (
    <div className="race">
      {[slowA, lead, slowB].map((x, i) => (
        <div className="lane" key={i}>
          <div className={`runner ${i === 1 ? 'runner--lead' : ''}`} style={{left: `${x}%`}} />
        </div>
      ))}
      <div className="finish" />
    </div>
  );
}

function Headlines() {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const block = headlines.find((h) => t >= h.from && t < h.to);
  if (!block) return null;
  const out = interpolate(frame, [f(block.to) - 5, f(block.to)], [1, 0], clamp);
  const cardIn = enter(frame, f(block.from), 8);
  return (
    <div className={`headline ${block.race ? 'headline--card' : ''}`} style={{opacity: out}}>
      {block.race && <div className="headline-card-bg" style={{opacity: cardIn, transform: `scale(${0.94 + 0.06 * cardIn})`}} />}
      {block.lines.map((l) => (
        <Rise key={l.text} frame={frame} at={f(l.at)}
          className={`hl ${l.accent ? 'hl--accent' : ''} ${l.small ? 'hl--small' : ''}`}>
          {l.text}
        </Rise>
      ))}
      {block.race && <RaceCard frame={frame} />}
      {block.cta && (
        <Rise frame={frame} at={f(61.7)} className="cta-pill">Follow for more</Rise>
      )}
    </div>
  );
}

// ── Word-timed captions ───────────────────────────────────────────────────
function Captions() {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  if (captionsHidden.some(([a, b]) => t >= a && t < b)) return null;
  const chunk = chunks.find((c) => t >= c.start && t < c.end);
  if (!chunk) return null;
  const pop = enter(frame, f(chunk.start), 4);
  const activeIndex = chunk.words.filter((w) => t >= w.t).length - 1;
  return (
    <div className="captions" style={{transform: `scale(${0.9 + 0.1 * pop})`, opacity: pop}}>
      {chunk.words.map((w, i) => {
        const active = i === activeIndex;
        const said = i <= activeIndex;
        return (
          <span key={i}
            className={`w ${w.key ? 'w--key' : ''} ${active ? 'w--active' : ''}`}
            style={{opacity: said ? 1 : 0.55}}>
            {w.text}
          </span>
        );
      })}
    </div>
  );
}

// ── Recurring motif: the lightbulb ───────────────────────────────────────
function Bulb({on, size = 1}: {on: number; size?: number}) {
  return (
    <div className="bulb" style={{transform: `scale(${size})`}}>
      <div className="bulb-glow" style={{opacity: on}} />
      <div className="bulb-ray bulb-ray--l" style={{opacity: on}} />
      <div className="bulb-ray bulb-ray--c" style={{opacity: on}} />
      <div className="bulb-ray bulb-ray--r" style={{opacity: on}} />
      <div className="bulb-glass" style={{background: on > 0.5 ? '#F2B33D' : '#CFC6B4'}} />
      <div className="bulb-base" />
    </div>
  );
}

// ── Inserts (sequence-local frames; `rel` converts source seconds) ────────
function Techniques({from}: {from: number}) {
  const frame = useCurrentFrame();
  const rel = (s: number) => f(s) - f(from);
  const count = Math.round(interpolate(frame, [rel(11.3), rel(13.3)], [0, 1000], {...clamp, easing: Easing.out(Easing.quad)}));
  const cards = [
    {at: 9.32, tag: 'TECHNIQUE 01', name: 'Active Recall', rot: -4, color: '#2E6F73', top: 250},
    {at: 10.08, tag: 'TECHNIQUE 02', name: 'Feynman Technique', rot: 3, color: '#F2B33D', top: 520},
  ];
  return (
    <AbsoluteFill className="scene scene--paper">
      {cards.map((c) => {
        const p = enter(frame, rel(c.at), 10);
        return (
          <div key={c.name} className="tech-card" style={{
            top: c.top, opacity: p, borderLeftColor: c.color,
            transform: `translateX(-50%) perspective(900px) rotateY(${(1 - p) * -50}deg) rotate(${c.rot}deg) translateY(${(1 - p) * 40}px)`,
          }}>
            <div className="tech-tag">{c.tag}</div>
            <div className="tech-name">{c.name}</div>
          </div>
        );
      })}
      {[-14, 6, -2, 12, -8].map((r, i) => {
        const p = enter(frame, rel(10.9) + i * 4, 10);
        return <div key={i} className="paper-sheet" style={{
          left: 130 + i * 170, opacity: p,
          transform: `translateY(${(1 - p) * 120}px) rotate(${r * p}deg)`,
        }}><i /><i /><i /></div>;
      })}
      <div className="counter" style={{opacity: enter(frame, rel(11.3), 6)}}>
        <div className="counter-num">{count >= 1000 ? '1000s' : count}</div>
        <div className="counter-sub">of research papers</div>
      </div>
    </AbsoluteFill>
  );
}

function Learning({from}: {from: number}) {
  const frame = useCurrentFrame();
  const rel = (s: number) => f(s) - f(from);
  const on = enter(frame, rel(18.5), 6);
  const underline = enter(frame, rel(18.7), 10);
  return (
    <AbsoluteFill className="scene scene--paper">
      <div style={{position: 'absolute', top: 420, left: '50%', marginLeft: -90}}><Bulb on={on} size={1.5} /></div>
      <div className="learn-stack">
        <Rise frame={frame} at={0} className="learn-small">the skill is</Rise>
        <Rise frame={frame} at={rel(18.5)} className="learn-big">LEARNING</Rise>
        <div className="learn-underline" style={{transform: `scaleX(${underline})`}} />
        <Rise frame={frame} at={rel(19.12)} className="learn-serif">how to learn.</Rise>
      </div>
    </AbsoluteFill>
  );
}

function Change({from}: {from: number}) {
  const frame = useCurrentFrame();
  const rel = (s: number) => f(s) - f(from);
  const rows = [
    {at: 30.98, text: 'Machine aa jaaye'},
    {at: 32.58, text: 'Kaam replace ho'},
    {at: 33.46, text: 'Duniya badlegi'},
    {at: 34.76, text: 'Tech badlegi'},
    {at: 36.24, text: 'Skills badlengi'},
  ];
  const active = rows.filter((r) => frame >= rel(r.at)).length - 1;
  const robot = enter(frame, 0, 10);
  return (
    <AbsoluteFill className="scene scene--paper">
      <div className="globe" style={{transform: `rotate(${frame * 2}deg)`}} />
      <div className="robot" style={{opacity: robot, transform: `translateY(${(1 - robot) * 40 + 6 * Math.sin(frame / 8)}px)`}}>
        <div className="robot-antenna" /><div className="robot-head"><i /><i /></div><div className="robot-body" />
      </div>
      <div className="change-list">
        {rows.map((r, i) => {
          const p = enter(frame, rel(r.at), 8);
          return (
            <div key={r.text} className={`change-row ${i === active ? 'change-row--active' : ''}`}
              style={{opacity: p, transform: `translateX(${(1 - p) * -40}px)`}}>
              <span />{r.text}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
}

function Editing({from}: {from: number}) {
  const frame = useCurrentFrame();
  const rel = (s: number) => f(s) - f(from);
  const before = enter(frame, 0, 8);
  const cross = enter(frame, rel(43.1), 5);
  const today = enter(frame, rel(43.68), 10);
  const playhead = interpolate(frame, [rel(43.9), rel(45.2)], [5, 92], clamp);
  const clips = ['#2E6F73', '#2F8FD8', '#F2B33D', '#2E6F73', '#7B5CD6'];
  return (
    <AbsoluteFill className="scene scene--paper">
      <div className="ed-card ed-card--before" style={{opacity: before * (1 - 0.45 * today), transform: `translateY(${(1 - before) * 30}px)`}}>
        <div className="ed-small">Computer se pehle</div>
        <div className="ed-title">“Video Editor”?</div>
        <div className="ed-cross" style={{opacity: cross, transform: `scale(${1.6 - 0.6 * cross})`}}>✕</div>
      </div>
      <div className="ed-arrow" style={{opacity: today}}>↓</div>
      <div className="ed-card ed-card--today" style={{opacity: today, transform: `translateY(${(1 - today) * 80}px)`}}>
        <div className="ed-small ed-small--accent">AAJ</div>
        <div className="ed-title ed-title--light">Video Editing ✓</div>
        <div className="timeline">
          {clips.map((c, i) => <div key={i} className="clip" style={{background: c}} />)}
          <div className="playhead" style={{left: `${playhead}%`}} />
        </div>
      </div>
    </AbsoluteFill>
  );
}

function Payoff({from}: {from: number}) {
  const frame = useCurrentFrame();
  const rel = (s: number) => f(s) - f(from);
  const horizon = enter(frame, 0, 30);
  const glow = enter(frame, rel(59.6), 8);
  return (
    <AbsoluteFill className="scene scene--dark">
      <div className="payoff-stack">
        <Rise frame={frame} at={rel(57.28)} className="payoff-small">The most important skill</Rise>
        <Rise frame={frame} at={rel(58.5)} className="payoff-small">is the ability to</Rise>
        <Rise frame={frame} at={rel(59.6)} className="payoff-big">LEARN NEW</Rise>
        <Rise frame={frame} at={rel(60.26)} className="payoff-big payoff-big--accent">SKILLS.</Rise>
      </div>
      <div className="horizon" style={{opacity: horizon, transform: `translate(-50%, ${(1 - horizon) * 120}px)`}} />
      <div style={{position: 'absolute', top: 1150 + (1 - horizon) * 120, left: '50%', marginLeft: -90}}>
        <Bulb on={glow} />
      </div>
    </AbsoluteFill>
  );
}

function InsertScene({insert}: {insert: Insert}) {
  const frame = useCurrentFrame();
  const len = f(insert.to) - f(insert.from);
  const inP = enter(frame, 0, 5);
  const outP = interpolate(frame, [len - 4, len], [1, 0], clamp);
  const body = (() => {
    switch (insert.kind) {
      case 'techniques': return <Techniques from={insert.from} />;
      case 'learning': return <Learning from={insert.from} />;
      case 'change': return <Change from={insert.from} />;
      case 'editing': return <Editing from={insert.from} />;
      case 'payoff': return <Payoff from={insert.from} />;
    }
  })();
  return (
    <AbsoluteFill style={{opacity: Math.min(inP, outP), transform: `scale(${1.04 - 0.04 * inP})`}}>
      {body}
    </AbsoluteFill>
  );
}

export function EditedReel() {
  return (
    <AbsoluteFill className="reel">
      <Footage />
      <Headlines />
      {inserts.map((ins) => (
        <Sequence key={ins.kind} name={ins.kind} from={f(ins.from)} durationInFrames={f(ins.to) - f(ins.from)}>
          <InsertScene insert={ins} />
        </Sequence>
      ))}
      <Captions />
    </AbsoluteFill>
  );
}
