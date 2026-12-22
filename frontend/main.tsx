import React from "react";
import {createRoot} from "react-dom/client";
import "@fontsource-variable/dm-sans";
import "./style.css";
import {Pitch} from "./pitch";
import "./studio.css";
import {initLiquidImmersion} from "./liquid-immersion";

const params = new URLSearchParams(location.search);
const product = params.get("pitch");
const campaigns = [
  ["citrus_cleaner", "citrus", "Botanical citrus cleaner", "Freshly", "clean."],
  ["hibiscus_wash", "bloom", "Hibiscus body wash", "In full", "bloom."],
  ["bamboo_toothbrush", "bamboo", "Bamboo toothbrush", "Casa", "Viva"],
];

function MotionStudy() {
  const canvas = React.useRef<HTMLCanvasElement>(null);
  React.useEffect(()=>{
    const motion = initLiquidImmersion(canvas.current!);
    return ()=>motion.destroy();
  },[]);
  return <canvas ref={canvas} aria-hidden="true"/>;
}

function Addendum() {
  const [id,choose]=React.useState(campaigns[0][0]);
  const [format,resize]=React.useState("1x1");
  const [play,toggle]=React.useState(false);
  return <details id="extras" onToggle={e=>{if(!e.currentTarget.open)toggle(false)}}>
    <summary>Addendum · Quick comparisons and side tests</summary>
    <h2>Same brief, two languages</h2>
    <p>Check the product name and line breaks at the final size. Open either image to inspect the exported PNG.</p>
    <select aria-label="Product" value={id} onChange={e=>choose(e.target.value)}>
      {campaigns.map(([key,,,line,accent])=><option key={key} value={key}>{line} {accent}</option>)}
    </select>
    <select aria-label="Format" value={format} onChange={e=>resize(e.target.value)}>
      {["1x1","9x16","16x9"].map(f=><option key={f} value={f}>{f.replace("x",":")}</option>)}
    </select>
    <div className="comparison">{["en","es-MX"].map(lang=>{
      const src="./run/"+id+"/"+format+"/"+lang+".png";
      return <a key={lang} href={src}>{lang==="en"?"English":"Español (MX)"}<img src={src} alt={id+" "+lang+" "+format}/></a>
    })}</div>
    <h2>Bloom · Light on water</h2>
    <p>Can we give a still photograph a sense of movement? Compare the original petal detail with a layer of light and drifting petals drawn in the browser. The exported posts stay unchanged.</p>
    <div className="study"><img src="./immersive/hibiscus.webp" alt="Hibiscus petal detail"/>
      {play && <MotionStudy/>}
      <button aria-pressed={play} onClick={()=>toggle(!play)}>{play?"Return to still":"Try liquid effect"}</button>
    </div>
    <h2>What if the photos are missing?</h2>
    <p>In a separate empty folder, the mock provider creates three synthetic test images. A second run reuses all three from cache. This checks the workflow without calling an image model.</p>
    <a href="./run/fixture.json">Compare both run logs ↗</a>
    <a href="./run/synthetic.png">View synthetic sample ↗</a>
  </details>
}

function Studio() {
  return <main className="cas">
    <header><b>Creative Automation Studio</b><a href="./guide.html" style={{marginLeft:"auto"}}>Guide</a><a href="#process" onClick={()=>{document.querySelector<HTMLDetailsElement>("#process")!.open=true}}>Behind the work ↓</a></header>

    <section className="signature">
      <img alt="Freshly clean. Savia Botanical Citrus Cleaner in a sunlit spiral of lemon and water." src="./citrus-hero.jpg"/>
      <a className="glassLaunch" href={import.meta.env.VITE_PRIVATE_CINEMA ? "../r07.html?lang=en" : "?pitch=citrus_cleaner"}>LAUNCH LIVE SHOWCASE ↗</a>
    </section>
    <p className="provenance">Anthony Bonnet · Creator · Creative Automation Studio · R58 · Savia</p>
    <h2 id="campaigns">Campaign Showcases</h2>
    <p>Explore the campaign outputs, motion, localization and reusable creative assets.</p>
    <div className="pitchLinks showcases">
      {campaigns.map(([id, art, name, line, accent], i) =>
        <a className="campaign" key={id} href={import.meta.env.VITE_PRIVATE_CINEMA ? ["../r07.html?lang=en","./bloom/r2.html","../casa.html?lang=en"][i] : "?pitch=" + id}>
          <img src={"./immersive/" + art + ".webp"} alt=""/>
          <div><small>0{i+1} / {["Savia Citrus","Savia Bloom","Casa Viva"][i]} · {name}</small>
            <h1>{line}<br/><i>{accent}</i></h1>
            <span>View presentation ↗</span>
          </div>
        </a>)}
    </div>

    <p>Placement presentations &nbsp; {campaigns.map(([id],i)=><a key={id} style={{marginRight:16}} href={"?pitch="+id}>{["Citrus","Bloom","Casa Viva"][i]} ↗</a>)}</p>
    <details><summary>Build &amp; Delivery</summary><p>Anthony Bonnet · Creator · Creative Automation Studio · R58 · Savia</p><a href="./delivery.json" download>Build manifest ↓</a> · <a href="./run/index.html">Review campaign exports ↗</a></details>
    <details id="notes">
      <summary>Presenter notes · Three-minute tour</summary>
      <h2>00:00 · Citrus starts with a photograph</h2>
      <p>Open Freshly clean and choose Present. Move from square to portrait and landscape. Watch where the bottle sits as the headline moves. Escape returns to the campaign.</p>
      <code>collection.yaml → resolve → render → export</code>
      <h2>01:00 · Bloom starts with a detail</h2>
      <p>Follow the hibiscus from the bottle to the petal and water droplets. Switch to Español. In the addendum, compare the English and Mexican Spanish posts side by side. Check that the translated name fits.</p>
      <code>pipeline.demo → localized labels → PNG comparison</code>
      <h2>02:00 · Bamboo starts with an editorial choice</h2>
      <p>Open Casa Viva and choose Review creative. Mark a placement Revise, reopen it and choose Keep. Export the history to see both decisions and the exact image they refer to.</p>
      <code>pipeline.pitch → IndexedDB → JSON export</code>
    </details>
    <Addendum/>
    <details id="reflections"><summary>Reflections &amp; Next Steps</summary>
    <h2>Now</h2><p>Structured briefs reuse supplied images across localized formats. The optional provider handles missing assets. Offline tests use synthetic images. The private showcases demonstrate Creative Director controls, localized narration in Citrus and file size comparisons. Live API execution remains unverified.</p>
    <h2>Next</h2><p>Explore a MediaPipe Gesture Loupe. Point to inspect, pinch to magnify and compare original and optimized details. Confirm deliberate thumb ratings separately from navigation. Keep the camera off by default, process locally, retain no video and infer no personal characteristics. Offer the same actions by keyboard, mouse and touch.</p>
    <p>Test Japanese and Thai font coverage, shaping, line breaks, fallback, missing glyphs, overflow, replacement labels and localized calls to action. Qualify narration and captions with native speakers.</p>
    <h2>Later</h2><p>Evaluate Tavily and Perplexity for cited Creative Compass market research, refine briefs with evidence, expand multimodal generation and measure conversions only with consent.</p></details>
    <details id="process" onToggle={e=>{if(e.currentTarget.open)e.currentTarget.scrollIntoView()}}>
      <summary>From brief to campaign</summary>
      <p>One brief supplies the copy for all three products. Open a presentation to compare eight placements, switch between English and Mexican Spanish, and export your review. Decisions stay in this browser.</p>
      <a href="./run/index.html">All core posts · 1:1 · 9:16 · 16:9 ↗</a>
      <a href="./run/manifest.json">Run manifest ↗</a>
      <a href="./guide.html">Illustrated workflow guide ↗</a>
    </details>
    <footer>Created by Anthony Bonnet · <a href="https://enkaisystems.com/">Enkai Systems</a> · <a href="https://enkaiinteractive.com/">Enkai Interactive</a></footer>
  </main>
}
createRoot(document.getElementById("root")!).render(
  campaigns.some(([id])=>id===product) ?
    <Pitch product={product!} locale={params.get("lang")==="es-MX"?"es-MX":"en"}/> : <Studio/>
);
