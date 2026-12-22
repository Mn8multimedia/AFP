import React, { useEffect, useState } from "react";
import { get, update } from "idb-keyval";
import "./pitch.css";

type FileInfo = { sha256: string; bytes: number };
type Card = {
  product: string;
  locale: string;
  slot: string;
  placement: string;
  aspect_ratio: string;
  name: string;
  message: string;
  w: number;
  h: number;
  source: string;
  review: string;
  contrast: number | null;
  png: FileInfo;
  webp: FileInfo;
};
type Data = {
  campaign: string;
  policy: string;
  version: string;
  built: string;
  cards: Card[];
  rules: { ink: string; paper: string; type: string; evidence: string[] };
  families: Record<string, { name: string; accent: string; setting: string }>;
};
const url = (c: Card, f: "png" | "webp" = "webp") =>
  "./pitch/" + c[f].sha256 + "." + f;
const ratio = (c:Card) => c.aspect_ratio === "300:157" ? "≈1.91:1" : c.aspect_ratio;
const label = (c:Card) => ratio(c)+" · "+c.placement.split(" ·")[0]+" · "+c.w+" × "+c.h+" px";
const filename = (c:Card) => [c.product,c.locale,c.slot,c.aspect_ratio.replace(":","x"),c.w+"x"+c.h].filter((s,i,a)=>a.indexOf(s)===i).join("-");
const ids = ["citrus_cleaner", "hibiscus_wash", "bamboo_toothbrush"];
const art = ["citrus", "bloom", "bamboo"];
type Vote = "Keep" | "Revise" | "Skip" | null;
type Entry = {
  at: string;
  choice: Vote;
  hash: string;
  aspectRatio?: string; width?: number; height?: number;
  slot: string;
  policy: string;
};
function Decisions({ data, cards }: { data: Data; cards: Card[] }) {
  const { product, locale } = cards[0];
  const key = ["savia", "director-v1", data.campaign, product, locale].join(
    "/",
  );
  const [log, setLog] = useState<Entry[]>([]),
    [busy, lock] = useState(true),
    [error, fail] = useState(false),
    [pos, pick] = useState(0);
  const id = (c: Card) => c.slot + "/" + c.png.sha256;
  const latest = (events: Entry[]) =>
    new Map(
      events
        .filter((e) => e.policy === data.policy)
        .map((e) => [e.slot + "/" + e.hash, e.choice]),
    );
  const votes = latest(log);
  const next = (events: Entry[], from: number) => {
    const seen = latest(events);
    return cards.findIndex(
      (_, i) => !seen.get(id(cards[(i + from) % cards.length])),
    );
  };
  useEffect(() => {
    get<Entry[]>(key)
      .then((rows) => {
        const history = rows || [];
        setLog(history);
        pick(next(history, 0));
        lock(false);
      })
      .catch(() => fail(true));
  }, [key]);
  async function record(choice: Vote) {
    if (busy) return;
    lock(true);
    const card = cards[pos];
    try {
      let history: Entry[] = [];
      await update<Entry[]>(
        key,
        (old) =>
          (history = [
            ...(old || []),
            {
              at: new Date().toISOString(),
              choice,
              slot: card.slot, aspectRatio: card.aspect_ratio, width: card.w, height: card.h,
              hash: card.png.sha256,
              policy: data.policy,
            },
          ]),
      );
      setLog(history);
      const offset = next(history, pos + 1);
      pick(
        choice === null
          ? pos
          : offset < 0
            ? -1
            : (pos + 1 + offset) % cards.length,
      );
      lock(false);
    } catch {
      fail(true);
    }
  }
  function download() {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(
      new Blob([JSON.stringify({ key, history: log }, null, 2)], {
        type: "application/json",
      }),
    );
    a.download = product + "-" + locale + "-decisions.json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 3000);
  }
  const current = cards[pos];
  return (
    <div className="decisions">
      {current && (
        <img
          src={url(current)}
          alt={current.name + " · " + current.placement}
        />
      )}
      <div>
        <small>Creative director · {locale}</small>
        <h3>{current ? label(current) : "Review complete"}</h3>
        {error ? (
          <p role="alert">
            Local storage unavailable. Reload before continuing. Your last
            change may be unsaved.
          </p>
        ) : (
          <>
            {current && (
              <div className="pitchLinks">
                {(["Keep", "Revise", "Skip"] as const).map((v) => (
                  <button disabled={busy} key={v} onClick={() => record(v)}>
                    {v}
                  </button>
                ))}
                {votes.get(id(current)) && (
                  <button disabled={busy} onClick={() => record(null)}>
                    Clear choice
                  </button>
                )}
              </div>
            )}
            <p aria-live="polite">
              {["Keep", "Revise", "Skip"]
                .map(
                  (v) =>
                    v +
                    " " +
                    cards.filter((c) => votes.get(id(c)) === v).length,
                )
                .join(" · ")}
            </p>
            <div className="choices">
              {cards.map((c, i) => (
                <button
                  key={id(c)}
                  disabled={busy}
                  aria-pressed={i === pos}
                  onClick={() => pick(i)}
                >
                  {ratio(c)} · {c.placement.split(" ·")[0]} · {votes.get(id(c)) || "Open"}
                </button>
              ))}
            </div>
            <p>
              One tap saves and advances. Select any placement to change it.
              Only the latest choice per version counts. This browser only.
            </p>
            <button disabled={!log.length} onClick={download}>
              Export decision history ↓
            </button>
          </>
        )}
      </div>
    </div>
  );
}
export function Pitch({
  product,
  locale = "en",
  quick = false,
}: {
  product: string;
  locale?: string;
  quick?: boolean;
}) {
  const [data, load] = useState<Data | null>(null),
    [failed, fail] = useState(false),
    [paused, pause] = useState(false),
    [selected, select] = useState("1x1"),
    [split, slide] = useState(50);
  useEffect(() => {
    fetch("./pitch/index.json")
      .then((r) => r.json())
      .then(load)
      .catch(() => fail(true));
  }, []);
  if (!data)
    return (
      <p>
        {failed
          ? "Showcase unavailable. Run python -m pipeline.pitch before building the Studio."
          : "Loading campaign…"}
      </p>
    );
  const index = ids.indexOf(product);
  const family = data.families[ids[index]];
  const cards = data.cards.filter(
    (c) => c.product === ids[index] && c.locale === locale,
  );
  if (!cards.length) return <p>Campaign language unavailable.</p>;
  const current = cards.find((c) => c.slot === selected)!,
    banner = cards.find((c) => c.slot === "3x1")!;
  const sum = (f: "png" | "webp") => cards.reduce((a, b) => a + b[f].bytes, 0);
  const decisions = (
    <Decisions key={product + locale} data={data} cards={cards} />
  );
  if (quick) return decisions;
  const language = locale === "en" ? "es-MX" : "en";

  return (
    <div className="pitch"><div className="provenance">Anthony Bonnet · Creator · Creative Automation Studio · R58 · Savia</div>
      <nav>
        <a href="./">← Studio</a>
        {ids.map((id,n)=>id!==product && <a key={id} href={"?pitch="+id+"&lang="+locale}>
          0{n+1} / {data.families[id].name} ↗
        </a>)}
        <a href={"?pitch=" + product + "&lang=" + language}>
          {language === "en" ? "English" : "Español"}
        </a>
      </nav>
      {product === "hibiscus_wash" && <Bloom spanish={locale==="es-MX"}/>}
      <div className="pitchHero">
        <div>
          <small>0{index+1} / Spring Refresh 2027 · Mexico · {locale}</small>
          <h1>{family.name}</h1>
          <h3>{current.message}</h3>
          <p>
            {current.name} · {family.setting}
          </p>
          <div className="pitchLinks">
            <Slides cards={cards} all={data.cards}/><a href="#formats">1:1 · 9:16 · 16:9 ↓</a><a href="#social">Explore ads ↓</a>
            <a href="#decide">Review creative ↓</a>
          </div>
        </div>
        {index===2?<Casa/>:<img
          src={"./immersive/"+art[index]+".webp"}
          alt={current.name}
        />}
      </div>
      <section>
        <small>01 / Scrolling banner · 3:1</small>
        <button className="pauseBanner" onClick={() => pause(!paused)}>
          {paused ? "Resume" : "Pause"} motion
        </button>
        <div className="ribbon">
          <div style={{ animationPlayState: paused ? "paused" : "running" }}>
            {[0, 1, 2, 3].map((i) => (
              <img key={i} alt={i ? "" : banner.message} src={url(banner)} />
            ))}
          </div>
        </div>
      </section>
      <section id="social">
        <small>02 / Campaign gallery</small>
        <h2>One brief, eight placements</h2>
        <p>
          Choose a placement to inspect the export. Switch language above for
          the matching campaign.
        </p>
        <div className="pitchGrid">
          {cards.map((c) => (
            <button
              key={c.slot}
              aria-pressed={selected === c.slot}
              onClick={() => {
                select(c.slot);
                document.getElementById("inspect")?.scrollIntoView();
              }}
            >
              <img src={url(c)} alt={c.name} />
              <strong>{ratio(c)}</strong> · {c.placement.split(" ·")[0]}<br/>{c.w} × {c.h} px
            </button>
          ))}
        </div>
      </section>
      <section id="inspect">
        <small>03 / Measured file sizes · {locale}</small>
        <h2>
          {(sum("png") / 1e6).toFixed(2)} MB → {(sum("webp") / 1e6).toFixed(2)}{" "}
          MB
        </h2>
        <p>
          {(100 - (100 * sum("webp")) / sum("png")).toFixed(1)}% smaller across
          eight WebP files compared with their PNG exports. Transfer time,
          conversions and ROI are unmeasured.
        </p>
        <div className="inspection">
          <div>
            <div className="wipe">
              <img src={url(current)} alt="WebP" />
              <img
                style={{ clipPath: "inset(0 " + (100 - split) + "% 0 0)" }}
                src={url(current, "png")}
                alt="PNG"
              />
              <i style={{ left: split + "%" }} />
            </div>
            <input
              type="range"
              aria-label="Compare PNG and WebP"
              value={split}
              onChange={(e) => slide(+e.target.value)}
            />
          </div>
          <div>
            <h3>{label(current)}</h3>
            <p>Drag to compare PNG on the left with WebP on the right.</p>
            <div className="pitchLinks">
              {(["png", "webp"] as const).map((f) => (
                <a
                  download={filename(current) + "." + f}
                  key={f}
                  href={url(current, f)}
                >
                  {f.toUpperCase()} · {Math.round(current[f].bytes / 1000)} KB ↓
                </a>
              ))}
            </div>
            <p>
              {current.source === "native reuse"
                ? "Operator-attested native image"
                : "Supplied imagery"}{" "}
              · {current.review || "Visual review pending."}
            </p>
            {selected === "google" && (
              <p>Separate headline for display ads · {current.message}</p>
            )}
          </div>
        </div>
      </section>
      <section id="formats">
        <small>04 / Pipeline outputs · {locale}</small>
        <h2>Three core formats</h2>
        <p>{current.name} · {current.message}</p>
        <div className="pitchGrid coreFormats">
          {cards.filter(c=>["1x1","9x16","16x9"].includes(c.slot)).map(c=>
            <a key={c.slot} download={filename(c)+"-core.png"} href={"./run/"+product+"/"+c.slot+"/"+locale+".png"}>
              <img src={"./run/"+product+"/"+c.slot+"/"+locale+".png"} alt={label(c)+" · "+c.name}/>
              <strong>{ratio(c)}</strong> · {c.w} × {c.h} px<br/>Download PNG ↓
            </a>)}
        </div>
        <p><a href="./run/index.html">Browse all exported posts ↗</a></p>
      </section>
      <section id="decide">
        <small>05 / Human Preference Intelligence</small>
        <h2>Which ads should move forward?</h2>
        {decisions}
      </section>
      <section>
        <small>
          06 / Brand compliance · working guidelines v{data.version}
        </small>
        <h2>What passed and what needs review</h2>
        <p>
          All eight placements matched the product family and passed the listed
          phrase screen. {cards.filter((c) => c.contrast !== null).length}{" "}
          layouts use campaign text. Google display keeps copy separate.
        </p>
        <div className="swatches">
          {[data.rules.ink, data.rules.paper, family.accent].map((color) => (
            <span key={color}>
              <i style={{ background: color }} />
              {color}
            </span>
          ))}
        </div>
        <p>
          {data.rules.type}. Check the wordmark, crop, packaging and local
          phrasing by eye before approval.
        </p>
        <details>
          <summary>Claims screening · limited scope</summary>
          <p>
            Screened labels and headlines for {data.rules.evidence.join(", ")}.
            Rights, substantiation and legal approval remain open.
          </p>
        </details>
      </section>
    </div>
  );
}


const Flowers=React.lazy(()=>import("./Plumeria").then(m=>({default:m.Flowers})));
function Casa({running=true}:{running?:boolean}){
  return <div className="casaStill">
    <img className="plate" src="./immersive/bamboo.webp" alt="Casa Viva"/>
    <img className="frangipani" src="./immersive/plumeria.webp" alt=""/>
    <React.Suspense fallback={null}><Flowers running={running}/></React.Suspense>
  </div>;
}

function Slides({cards,all}:{cards:Card[],all:Card[]}) {
  const ref=React.useRef<HTMLDialogElement>(null);
  const [i,set]=useState(0), [open,toggle]=useState(false), [auto,play]=useState(false);
  const [paired,pair]=useState(false), [tour,tourMode]=useState(false), [sound,mute]=useState(true);
  const [lang,language]=useState(cards[0].locale);
  const es=lang==="es-MX";
  const deck=(tour?[...all.filter(c=>c.product===cards[0].product),...all.filter(c=>c.product!==cards[0].product)]:all.filter(c=>c.product===cards[0].product)).filter(c=>c.locale===lang);
  const card=deck[i]||deck[0];
  const other=all.find(c=>c.product===card.product && c.slot===card.slot && c.locale!==lang)!;
  const [intro,showIntro]=useState(false);
  const ownsScreen=React.useRef(false);
  const audio=React.useRef<AudioContext|null>(null);
  const voice=React.useRef<HTMLAudioElement|null>(null);
  const [notice,warn]=useState("");
  const stopSound=()=>{
    voice.current?.pause();voice.current=null;
    void audio.current?.close();audio.current=null;
  };
  function launch(record:boolean){
    set(0);showIntro(record);tourMode(record);language(cards[0].locale);pair(false);toggle(true);play(record);
    ref.current?.showModal(); if(record)ref.current?.focus();
    ownsScreen.current=!document.fullscreenElement;
    if(ownsScreen.current)void document.documentElement.requestFullscreen?.().catch(()=>warn("Use F11 for fullscreen"));
  }
  useEffect(()=>{
    if(!open||!auto)return;
    const t=setTimeout(()=>{
      if(intro){showIntro(false);return}
      if(i+1<deck.length){
        if(tour&&deck[i+1].product!==card.product)showIntro(true);
        set(i+1);
      }else play(false)
    },intro?(card.product==="bamboo_toothbrush"?7000:4000):5000);
    return ()=>clearTimeout(t);
  },[i,auto,open,deck.length,intro,tour,card.product]);
  useEffect(()=>{
    if(!open||!sound||(!auto&&tour))return;
    const ac=new AudioContext();audio.current=ac;
    void ac.resume().catch(()=>warn("Audio unavailable"));
    return stopSound;
  },[open,sound,auto,tour]);
  useEffect(()=>{
    const ac=audio.current;
    if(!open||!ac||!sound)return;
    const bus=ac.createGain(), now=ac.currentTime;
    bus.connect(ac.destination);bus.gain.value=.7;
    const notes=[[146.83,220,293.66,369.99],[110,220,277.18,329.63],[98,196,246.94,293.66],[130.81,196,261.63,329.63]][i%4];
    for(const [j,hz] of notes.entries()){
      const tone=ac.createOscillator(), env=ac.createGain(), t=now+j*.045;
      tone.frequency.value=hz;
      env.gain.setValueAtTime(0,t);env.gain.linearRampToValueAtTime(.043,t+.28);
      env.gain.exponentialRampToValueAtTime(.0001,t+4.9);
      tone.connect(env).connect(bus);tone.start(t);tone.stop(t+5);
    }
    if(i%8===0 && (!tour||intro)){
      const a=new Audio("./voice/"+lang+".wav");voice.current=a;
      void a.play().catch(e=>{if(e.name!=="AbortError")warn("Voice unavailable")});
    }
    return ()=>{
      voice.current?.pause();voice.current=null;
      if(ac.state!=="closed")bus.gain.setTargetAtTime(0,ac.currentTime,.035);
    };
  },[open,i,lang,sound,auto,tour]);
  function leave(){
    stopSound();play(false);toggle(false);warn("");
    if(ownsScreen.current&&document.fullscreenElement)void document.exitFullscreen().catch(()=>{});
    ref.current?.close();
  }
  const move=(delta:number)=>{showIntro(false);set(n=>Math.max(0,Math.min(deck.length-1,n+delta)))};
  return <>
    <button onClick={()=>launch(false)}>Present</button>
    <button onClick={()=>launch(true)}>{cards[0].locale==="en"?"Play all campaigns":"Reproducir campañas"}</button>
    <dialog ref={ref} tabIndex={-1} className={"casSlides"+(auto?" rolling":"")} aria-label="Campaign placements"
      onCancel={e=>{e.preventDefault();leave()}} onKeyDown={e=>{
        if(e.key==="ArrowRight")move(1);
        if(e.key==="ArrowLeft")move(-1);
        if(e.key==="Home"){showIntro(false);set(0)}
        if(e.key==="End"){showIntro(false);set(deck.length-1)}
        if(e.key.toLowerCase()==="p")play(x=>!x);
        if(e.key.toLowerCase()==="c")pair(x=>!x);
        if(e.key==="Escape"){e.preventDefault();leave()}
      }}>
      {open && intro && !paired && <article className={"opener "+card.product}>
        {card.product==="bamboo_toothbrush"?<Casa running={auto}/>: <img src={"./immersive/"+art[ids.indexOf(card.product)]+".webp"} alt={card.name}/>}
        <header><strong>savia</strong><p>{card.name}</p>
          <h2>{es?"Un nuevo comienzo":"Fresh starts,"}<br/><i>{es?"cada día.":"every day."}</i></h2>
          <b>{es?"Descubre Savia":"Discover Savia"}</b>
        </header>
      </article>}
      {open && (!intro || paired) && <section className="stage" key={card.png.sha256+paired}>
        {(paired?[card,other]:[card]).map(c=><figure key={c.locale}>
          <img src={url(c,"png")} alt={c.name+" · "+c.message}/>
          {paired&&<figcaption><a href={url(c,"png")} download={filename(c)+".png"}>{c.locale} · PNG ↓</a></figcaption>}
        </figure>)}
      </section>}
      <div className="deckControls" onMouseLeave={()=>{if(auto)ref.current?.focus()}}>
        <button aria-label="Previous" disabled={!i} onClick={()=>move(-1)}>←</button>
        <span aria-live="polite">{i+1} / {deck.length} · {ratio(card)} · {lang}</span>
        <button aria-label="Next" disabled={i===deck.length-1} onClick={()=>move(1)}>→</button>
        <button aria-label={auto?"Pause slides":"Play slides"} onClick={()=>{if(i===deck.length-1&&!auto)set(0);play(!auto)}}>{auto?"Ⅱ":"▶"}</button>
        <button aria-pressed={paired} onClick={()=>pair(!paired)}>{es?"Comparar":"Compare"}</button>
        <button onClick={()=>language(other.locale)}>{es?"EN":"ES"}</button>
        <button onClick={()=>mute(!sound)}>{sound?(es?"Silenciar":"Mute"):(es?"Sonido":"Sound")}</button>
        <button aria-label="Exit" onClick={leave}>×</button>
      </div>
      {notice&&<small role="status">{notice}</small>}
    </dialog>
  </>;
}
function Bloom({spanish}:{spanish:boolean}) {
  const scenes = [
    ["bloom", "Savia Bloom", spanish?"Flor de":"In full", spanish?"vida.":"bloom."],
    ["hibiscus", "Hibiscus", spanish?"Pétalo a":"Petal by", spanish?"pétalo.":"petal."],
    ["droplets", "Savia Bloom", spanish?"Gota a":"Drop by", spanish?"gota.":"drop."],
  ];
  return <div className="bloomStory">{scenes.map(([art,tag,title,accent],i)=>
    <section className="bloomFrame" key={art} id={"bloom"+i}>
      <img src={"./immersive/"+art+".webp"} alt=""/>
      <div><small>{i===0?"02 / ":""}{tag}</small>
        <h2>{title}<br/><i>{accent}</i></h2>
        <a href={i<2?"#bloom"+(i+1):"#formats"}>{i<2?(spanish?"Descubrir":"Explore"):(spanish?"Ver formatos":"View formats")} ↓</a>
      </div>
    </section>)}</div>;
}
