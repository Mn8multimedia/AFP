> ## Updated December 24-25, 2026: start with the improved version
> This is the improved version of the December 21 submission and the one to review first.
> **[Open the improved live showcase](https://enkaiinteractive.com/CAS/)** · [Showcase presentation with soundtrack](https://enkaiinteractive.com/CAS/lab/flagship.html) · [What changed since December 21](README.md#what-changed-since-december-21) · [Gallery](README.md#showcase-gallery) · [Reviewer notes](README.md#reviewer-notes)
>
> <sub>Looking for the original? The December 21, 2026 submission is archived here: [submission-2026-12-21](https://github.com/Mn8multimedia/AFP/tree/submission-2026-12-21). The public history of this repository starts on December 22; the December 21 original is preserved in that archive.</sub>

# Launch Creative Automation Studio

[**Watch the 3:26 campaign walkthrough**](https://enkaiinteractive.com/CAS/studio89/presentation.mp4) · [Captions (VTT)](https://enkaiinteractive.com/CAS/studio89/presentation.vtt) · [Run the Python pipeline](README.md#run-from-the-repository-root)

## Run the presentations

For a local build, follow the steps below. Use Python 3.12 and Node 22.12+ or 24. In the repository root, create and activate a virtual environment as shown in [README](README.md). Install dependencies and generate the offline examples.

~~~sh
python -m pip install -r requirements.txt
npm ci --prefix frontend
python bootstrap.py --studio
cd frontend
npm run preview -- --host 127.0.0.1 --port 5267 --strictPort
~~~

Open [the gallery](http://127.0.0.1:5267/). Choose Freshly clean, In full bloom or Casa Viva, then Present. Use the arrow keys, Home and End to move through the eight placements. Escape returns to the campaign. Switch languages from the campaign navigation. Use Studio to return to the gallery.

## Present or compare

Choose **Play all campaigns** on a campaign page to start with that product. Allow about 2 minutes 15 seconds for the three openings and 24 placements in the selected language. Each opening uses the matching recorded campaign line and an instrumental cue. **Present** opens a manual deck for one product. The controls hide during playback. Move to the bottom of the screen to show them.

Use **P** to pause or resume and **C** to compare both languages. Download the PNG under either proof. Arrow keys step between placements. Escape closes the deck. If your browser exits fullscreen first, press Escape again. Mute silences both score and speech.

The Casa Viva opening uses the clean courtyard plate, a supplied AI-generated plumeria cutout and procedural Three.js flowers. A still remains when reduced motion is enabled or WebGL 2 is unavailable. The flower is a presentation layer. Studio and CLI ads share the Savia layout when the brief selects `savia: true`. Clean display artwork remains free of added copy. The two prerecorded voice clips use Kokoro (af_heart and ef_dora) and the supplied campaign text. They do not regenerate when a trial brief changes.

## Inspect the work

Open Presenter notes for the walkthrough. Check 18 core PNGs and 48 review placements. The Addendum compares English and Mexican Spanish, previews a browser-only liquid overlay and links to the separate mock runs. Use the [review skill](skills/campaign-review/SKILL.md) to change the input and compare results. The older studio.yaml remains a two-product fixture.

- Open Behind the work for the run manifest. Follow a product ID from the [brief](briefs/collection.yaml) into the output files.
- Compare a placement in PNG and WebP. Keep or revise a design, reload, then export the decision history. Browser storage is local to the site, product and language.
- Run the [CLI example](README.md#run-from-the-repository-root) for three sizes per product and locale. These core exports are separate from the eight review placements.
- To run the UI checks in a second terminal, enter frontend and run `npx playwright install chromium` followed by `npm run qa`. Set QA_URL to your loopback preview address including the trailing slash if the port or path differs.

## Troubleshooting

If images are missing, stop the preview and run `python bootstrap.py --studio` from the repository root. Vite copies the snapshot files at build time. Always serve the build over HTTP. The browser resolves static files relative to the directory, including under /CAS/ with its trailing slash. A noindex tag is a search preference, not access control. Keep credentials, original project files and customer exports off any public server.

The sample needs no API key. See [missing assets](README.md#test-missing-assets) for the mock and optional paid paths. The rendered sample uses supplied artwork.

Created by Anthony Bonnet · [Enkai Systems](https://enkaisystems.com/) · [Enkai Interactive](https://enkaiinteractive.com/)
