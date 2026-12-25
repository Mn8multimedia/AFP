> ## Updated December 24-25, 2026: start with the improved version
> This is the improved version of the December 21 submission and the one to review first.
> **[Open the improved live showcase](https://enkaiinteractive.com/CAS/)** · [Flagship presentation with soundtrack](https://enkaiinteractive.com/CAS/lab/flagship.html) · [GenAI from start to finish](#genai-from-start-to-finish) · [What changed since December 21](#what-changed-since-december-21) · [Gallery](#showcase-gallery) · [Reviewer notes](#reviewer-notes)
>
> <sub>Looking for the original? The December 21, 2026 submission is archived here: [submission-2026-12-21](https://github.com/Mn8multimedia/AFP/tree/submission-2026-12-21). The public history of this repository starts on December 22; the December 21 original is preserved in that archive.</sub>

# Creative Automation Studio

[**Open the live Studio**](https://enkaiinteractive.com/CAS/) · [Explore the illustrated walkthrough](https://enkaiinteractive.com/CAS/guide.html) · [Browse campaign exports](https://enkaiinteractive.com/CAS/run/index.html)

**One campaign brief. Three products. 18 localized social posts.** When a headline changes just before launch, which ads need another review? This proof of concept gives a creative team a way to rebuild the campaign, identify exactly what changed and hand the next revision to a teammate or AI agent.

[**Watch the 3:26 campaign walkthrough**](https://enkaiinteractive.com/CAS/studio89/presentation.mp4) · [Captions (VTT)](https://enkaiinteractive.com/CAS/studio89/presentation.vtt) · [Run the Studio locally](START_HERE.md#run-the-presentations) · [AI handoff](skills/campaign-review/SKILL.md) · [Technical guide](docs/wiki/README.md)

[![Savia Citrus campaign. A yellow spray bottle surrounded by lemon slices and water, with the headline “Freshly clean.”](frontend/public/citrus-hero.jpg)](https://enkaiinteractive.com/CAS/)

*Savia Citrus · Savia Bloom · Casa Viva*  
Created by Anthony Bonnet

## GenAI from start to finish

The goal of this project is to show creative execution of AI workflows and systems working across systems: several tools chained into one campaign, from the first text prompt to a finished, directable experience. Layout, typography, exports and animation timing stay deterministic code, so a reviewer can reproduce them. The table follows the chain and says where to try each stage.

| Stage | What AI made | Where to see or try it | Limit |
| --- | --- | --- | --- |
| Text prompts to images | Campaign images for Bloom, Citrus and Casa Viva, and the lemonlimey style frames | The [gallery](#showcase-gallery); the flagship credits (button "CC Attribution" at <https://enkaiinteractive.com/CAS/lab/flagship.html>). The pipeline also has an OpenAI image adapter for missing assets: [`pipeline/providers.py`](pipeline/providers.py) | The image generators are not recorded. Live API image generation is unverified (see M6). |
| Images to 3D assets | 3D models made from images, with Claude and Codex in an AI-assisted workflow (the owner's account). The specific image-to-3D tools are not recorded | Flagship: "Download the hero can (GLB)" and "Download this study (GLB)" in the Material studio chapter; the 3D section of <https://enkaiinteractive.com/CAS/features.html> | The cans are procedural and the bamboo is a third-party CC BY model; neither was made this way (see the asset sources below). The live demo does not generate 3D. The Material Lab's maps from an image are a procedural estimate, not AI. |
| AI video | Campaign films and clips, made with Midjourney video, Remotion and Claude's native skills (the owner's account; the repository does not record which clip came from which tool) | The [3:26 walkthrough](https://enkaiinteractive.com/CAS/studio89/presentation.mp4); the campaign films in the [R89 gallery](https://enkaiinteractive.com/CAS/review89/gallery/) (Citrus, Bamboo, Bloom, in English and Mexican Spanish); the Bloom spots on the Bloom page | I did not check frame by frame which parts are AI-generated. |
| Animation | Not AI: scroll-driven 3D animation in code, with motion presets (Suspended, Dreamlike, Slow Motion, Organic, Energetic, Hyperspeed, Own speed) | Flagship, "Director" panel, "Motion" | Procedural. |
| Music | An original track, "Botanical Awakening", made with Suno | Flagship: choose "Sound on". The Director panel has a "Music" level | One fixed track. The site does not swap tracks or regenerate music. |
| Multilingual voice-over | Narration with the Kokoro voice model in English, Mexican Spanish, French, Italian and Portuguese | Bloom has a Language control (English, Mexican Spanish). Citrus plays five languages: [`r07.html?lang=it`](https://enkaiinteractive.com/CAS/review89/s/r07.html?lang=it) (also `en`, `es-MX`, `fr`, `pt`). The Studio's Voice-over Studio, <https://enkaiinteractive.com/CAS/?workspace&step=voice>, keeps review sessions by product, language and format | The clips were generated beforehand with Kokoro on a local machine, and the site plays them. New lines are made in the local studio, not in the browser. I did not listen to every clip. |
| Creative Director | Not a generator: it re-renders existing assets live | Flagship "Director": title, product name, can artwork (including your own picture), label material, lighting, background, liquid look, wind, music, effects and narration levels, motion; save, restore, export and load presets. Bloom has colour studies A to C | Changes the look and timing of existing assets. It makes no AI request. |

The live demo directs and reviews AI-made assets. It does not call a generator and makes no paid requests. New images, music and voice are made in external tools or the local studio.

### Built entirely in code

The lemonlimey cans, the water, the condensation beads and runoff, and the lighting are generated by code and rendered live in the browser with WebGL and Three.js. The can bodies are modelled from profiles in code, their metals and label materials are shader parameters, the condensation beads and the droplet runoff are generated and animated by code, the water forms are procedural meshes with a physical glass-and-water material, and the scene is staged with area lights and an environment built in code. The scroll position drives all of it, and the Director panel changes it live, so nothing in these scenes is a pre-rendered video. See it in the [flagship presentation](https://enkaiinteractive.com/CAS/lab/flagship.html) and the [Canception stage](https://enkaiinteractive.com/CAS/lab/canception.html).

Limits: the lemon is a downloaded GLB model, some scenes use photo backdrops, and the water forms are designed shapes, not a physical fluid simulation.

## What changed since December 21

- The live site at <https://enkaiinteractive.com/CAS/> now serves the second version of the Studio. The first version is kept whole in a private backup.
- The flagship presentation adds an original soundtrack and voice-over. Sound starts on the first click, key press or tap, and can be muted.
- The lemonlimey sequence was rebuilt: a shorter kaleidoscope sequence, a tall can with condensation rising through the centre, a scroll-driven orbit and exit, a smoother label change and a closer, moving close-up.
- Bloom, Citrus and Casa Viva gained kaleidoscope sequences later in their presentations. Pages say "presentation" where they said "film". Spanish still says "película".
- The flagship has a "Material studio" chapter. The bamboo pages say how the assets were made; see [Where the assets come from](#where-the-assets-come-from).
- Internal notes and evidence files were removed from the public package.

The original automation exercise covers three products and 18 localized posts. The expanded live experience adds SAVIA lemonlimey as a fourth showcase.

Checked: every changed file was fetched back over HTTPS from the live site and matched its release hash (81 of 81 on December 25), and an independent QA pass found no blocking defect. Not claimed: owner sign-off on every sequence, or testing on real phones, Safari or Firefox. Music and voice rights are covered in [one section below](#music-and-voice-rights).

## Showcase gallery

Stills from the live site at <https://enkaiinteractive.com/CAS/>, captured on December 25, 2026 at 1920x1080. Click a thumbnail for the full-size image.

<table>
<tr><td align="center" valign="top"><a href="docs/gallery/full/lemonlimey-hero.jpg"><img src="docs/gallery/thumb/lemonlimey-hero.jpg" width="260" alt="Lemonlimey flagship: the opening, a close look at the can top"></a><br><sub>Lemonlimey flagship: the opening, a close look at the can top</sub></td><td align="center" valign="top"><a href="docs/gallery/full/lemonlimey-canception.jpg"><img src="docs/gallery/thumb/lemonlimey-canception.jpg" width="260" alt="Lemonlimey flagship: Canception"></a><br><sub>Lemonlimey flagship: Canception</sub></td><td align="center" valign="top"><a href="docs/gallery/full/lemonlimey-can-light.jpg"><img src="docs/gallery/thumb/lemonlimey-can-light.jpg" width="260" alt="Lemonlimey flagship: the can in light"></a><br><sub>Lemonlimey flagship: the can in light</sub></td></tr>
<tr><td align="center" valign="top"><a href="docs/gallery/full/lemonlimey-product-reveal.jpg"><img src="docs/gallery/thumb/lemonlimey-product-reveal.jpg" width="260" alt="Lemonlimey flagship: product reveal"></a><br><sub>Lemonlimey flagship: product reveal</sub></td><td align="center" valign="top"><a href="docs/gallery/full/material-studio.jpg"><img src="docs/gallery/thumb/material-studio.jpg" width="260" alt="Material studio chapter of the flagship"></a><br><sub>Material studio chapter of the flagship</sub></td><td align="center" valign="top"><a href="docs/gallery/full/material-lab.jpg"><img src="docs/gallery/thumb/material-lab.jpg" width="260" alt="Material Lab: image to PBR material"></a><br><sub>Material Lab: image to PBR material</sub></td></tr>
<tr><td align="center" valign="top"><a href="docs/gallery/full/bamboo-visualizer.jpg"><img src="docs/gallery/thumb/bamboo-visualizer.jpg" width="260" alt="Bamboo Visualizer"></a><br><sub>Bamboo Visualizer</sub></td><td align="center" valign="top"><a href="docs/gallery/full/bamboo-grove.jpg"><img src="docs/gallery/thumb/bamboo-grove.jpg" width="260" alt="Living bamboo grove"></a><br><sub>Living bamboo grove</sub></td><td align="center" valign="top"><a href="docs/gallery/full/bloom.jpg"><img src="docs/gallery/thumb/bloom.jpg" width="260" alt="Savia Bloom"></a><br><sub>Savia Bloom</sub></td></tr>
<tr><td align="center" valign="top"><a href="docs/gallery/full/citrus.jpg"><img src="docs/gallery/thumb/citrus.jpg" width="260" alt="Savia Citrus"></a><br><sub>Savia Citrus</sub></td><td align="center" valign="top"><a href="docs/gallery/full/casa-viva.jpg"><img src="docs/gallery/thumb/casa-viva.jpg" width="260" alt="Casa Viva"></a><br><sub>Casa Viva</sub></td><td align="center" valign="top"><a href="docs/gallery/full/casa-viva-ritual.jpg"><img src="docs/gallery/thumb/casa-viva-ritual.jpg" width="260" alt="Casa Viva: bamboo toothbrush"></a><br><sub>Casa Viva: bamboo toothbrush</sub></td></tr>
</table>

## What this exercise tests

A consumer goods team launches hundreds of localized campaigns each month. Every new size or translation adds another chance to use the wrong photo, miss a copy change or send an outdated version for approval.

The [Savia brief](briefs/collection.yaml) models one launch in Mexico for urban parents. It specifies the audience, products and messages in English and Mexican Spanish. The team supplies the translations. The pipeline handles the repeated production work.

| Production problem | How the Studio helps |
| --- | --- |
| Designers rebuild the same ad for every format. | The pipeline lays out each photo and message at 1:1, 9:16 and 16:9, then saves PNGs by product, format and language. |
| A missing photo can stall a campaign. | The resolver looks for supplied artwork and cached images first. For missing images, choose the offline mock or explicitly authorize the [OpenAI image adapter](pipeline/providers.py). Live generation remains unverified. |
| Reviewers lose track of revisions. | Each run records source and output hashes in a manifest. The separate Studio gallery lets reviewers compare layouts and export their decisions. |

## What changed after one edit?

We changed the English headline from “Fresh starts, every day.” to “A little sunshine, every day.” and reran the brief under a new campaign ID in the same environment.

**All nine English posts changed. All nine Mexican Spanish posts stayed byte-for-byte identical.** Both runs reused the same three photographs and made zero image generation requests. A reviewer could focus on the nine changed designs.

This checks whether a copy revision stays within the intended language. People still review readability, brand fit and local relevance. The test does not measure campaign lift, cost savings or conversion rates.

## How AI agents can resume and refine a campaign

The [campaign review skill](skills/campaign-review/SKILL.md) includes a repeatable exercise, a handoff template and a prompt for the next agent. The agents share files and decisions, so a new session can continue without the original conversation.

1. **Production** saves the brief, source revision, command and output manifest.
2. **Review** pairs each post with its baseline by product, language and format. A reviewer records Keep, Revise or Skip and a reason.
3. **Refinement** takes one Revise item, changes one variable under a fresh campaign ID and checks which files changed. A person decides whether to accept the result.

You can run all three steps yourself or assign them to separate agents. The repository provides the scripts and review instructions. It does not start agents or grant approval automatically.

## Try the Savia campaign

Open a campaign in your browser and select **Present** to start the guided tour with sound.

| Campaign | What to try |
| --- | --- |
| [Citrus](https://enkaiinteractive.com/CAS/review89/s/r07.html?lang=en) | Switch to [Italian](https://enkaiinteractive.com/CAS/review89/s/r07.html?lang=it&rev=99) and compare the headlines and narration. |
| [Bloom](https://enkaiinteractive.com/CAS/review89/s/CAS/bloom/r2.html?study=a&lang=en) | Follow the body wash from the opening scene to the short films. |
| [Casa Viva](https://enkaiinteractive.com/CAS/review89/s/casa82.html?experience=casa-viva&lang=en) | Explore the bamboo toothbrush in 3D and inspect the material details. |

The hosted Studio includes additional languages, films and interactive scenes. The local exercise focuses on English and Mexican Spanish. The [earlier offline demo](docs/demo.mp4) and [its captions](docs/demo.srt) cover a two-product example.

- [Review the designs in the Studio](START_HERE.md#run-the-presentations) with the [presenter guide](docs/wiki/tour.md).
- [Rebuild the 18 PNGs with Python](#run-from-the-repository-root). The supplied campaign runs offline after setup and requires no API key.

## Run from the repository root

Use Python 3.12. The command-line workflow runs independently of the browser Studio. In Windows PowerShell, start from a fresh checkout.

~~~powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pipeline briefs/collection.yaml --resolve mock --export outputs
~~~

On macOS or Linux, use `python3.12` to create the environment and `source .venv/bin/activate` to activate it.

Open **`outputs/spring_refresh_2027/index.html`** to compare the posts. The adjacent `manifest.json` records which images the pipeline reused. For this brief, expect three reused images and zero calls to an image provider.

| Format | Dimensions | Example |
| --- | --- | --- |
| Square | 1080 × 1080 | `citrus_cleaner/1x1/en.png` |
| Vertical | 1080 × 1920 | `hibiscus_wash/9x16/es-MX.png` |
| Landscape | 1920 × 1080 | `bamboo_toothbrush/16x9/en.png` |

Follow the [English headline exercise](skills/campaign-review/SKILL.md#compare-an-editorial-change) to reproduce the comparison above. Use a new `campaign_id` to keep both versions. Rerunning the same ID replaces matching files.

Run `python -m pytest -q` to check the pipeline.

## Explore the presentations

The [Studio](START_HERE.md) shows eight placements per product and language. This review set includes a display ad with separate copy. The 18 PNGs above each include the campaign copy in the image.

## Test missing assets

Run the same example twice to see how the pipeline handles missing photography and reuses cached results.

~~~powershell
python -m pipeline briefs/example.yaml --resolve mock
python -m pipeline briefs/example.yaml --resolve mock
~~~

With an empty cache and no product photos, the first run creates two solid-color test images. The second reuses both. The Savia campaign uses supplied artwork throughout.

<details>
<summary>Optional paid image generation</summary>

Only run this example with permission to send prompts to OpenAI and incur charges. Set `OPENAI_API_KEY` in the process environment and confirm model access and usage rights. Use a separate working copy to preserve your exports.

~~~sh
python -m pipeline briefs/example.yaml --resolve openai --allow-paid --export outputs
~~~

Missing credentials or a provider error stop the run. The automated tests use simulated responses. A live provider response remains unverified.

</details>

## Design and limits

Pillow renders text separately from the photograph. The layout uses Georgia and Arial where available, then DejaVu Serif and Sans. Font substitutions can change line breaks. The compositor can shrink text to 16 px, so check longer translations at phone size.

Use `--export outputs` for campaign folders or `--export hub` for a local Studio snapshot. These are the two supported destinations. Keep credentials, prompts, customer exports and review history private.

[Release checklist](RELEASE.md) · [Live Studio](https://enkaiinteractive.com/CAS/)

## Why the bamboo generator is here

The Bamboo Visualizer (<https://enkaiinteractive.com/CAS/lab/bamboo.html>) and the living bamboo grove (<https://enkaiinteractive.com/CAS/lab/bamboo-cl1/index.html>) show bamboo, the material behind the Casa Viva toothbrush, as an adjustable 3D object and as a living scene. They answer a production question: once images and models exist, can a team inspect them in 3D and adjust the material before a campaign is built from them? The Material Lab (<https://enkaiinteractive.com/CAS/lab/>) turns a source image into physically based material maps that a reviewer can preview on a model.

## Where the assets come from

The showcases mix three kinds of asset. They are listed here as the site's own credits record them (the lemonlimey flagship has a "CC Attribution and credits" dialog). "Not recorded" means no licence or tool is written down in the project files.

**AI-generated**

| Asset | Source |
| --- | --- |
| Bloom, Citrus and Casa Viva images and 3D models | Custom generative AI images, and 3D models made from images with Claude and Codex in an AI-assisted workflow. The specific generators are not recorded. |
| Casa Viva plumeria flowers | A supplied AI-generated cutout plus procedural Three.js flowers. Licence not recorded. |
| Lemonlimey campaign imagery (style frames wrapped onto the can) | Generated style frames supplied by the studio. Licence not recorded. |
| Lemons and limes | The studio's own 3D model, built from an AI-generated picture; the limes are the lemon recoloured. Licence not recorded. |
| Campaign films and clips | Made with Midjourney video, Remotion and Claude's native skills, on the owner's account. Which clip came from which tool is not recorded. Licence terms for the generated footage are not recorded. |

**Procedural, made in code**

| Asset | Source |
| --- | --- |
| Both cans (Sleek and Standard, 355 ml) | Modelled in code from hand-entered profiles. No third-party model is used. |
| Condensation and liquid sculpture | Procedural. |
| Sound effects and ambience | Synthesised for the showcase. |
| Layout, typography and exports | Deterministic code, not AI. |

**Third-party and openly licensed**

| Asset | Author and licence |
| --- | --- |
| Bamboo model in the grove and flagship (chosen for its permissive licence) | ["Bamboo" by arthur](https://sketchfab.com/3d-models/bamboo-b2e6f889630e4ab593376a151836a3e1) ([profile](https://sketchfab.com/Arthur_mf)), [CC BY 4.0](http://creativecommons.org/licenses/by/4.0/). Modified: simplified into levels of detail, textures re-encoded to AVIF, mesh data compressed. |
| Forest ground and leaf textures | ambientCG [Ground037](https://ambientcg.com/view?id=Ground037), [Ground068](https://ambientcg.com/view?id=Ground068) and [Foliage001](https://ambientcg.com/view?id=Foliage001), [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Resized and re-encoded. |
| three.js | [MIT](https://github.com/mrdoob/three.js/blob/dev/LICENSE) |
| Fraunces and DM Sans fonts | SIL Open Font License 1.1 |

**Not recorded**

- Packaging artwork and campaign pictures supplied by the studio: licence not recorded.
- The Material studio botanicals (bamboo sprigs, silver dollar), carried over from the earlier SAVIA studio: licence not recorded.
- Which tool produced the bamboo source images used for the material maps: not recorded.

The Studio makes no paid generation requests.

## Music and voice rights

- **Music:** the flagship plays the owner's own "Botanical Awakening" track, made with Suno while the owner held a paid Suno subscription. The specific plan and its terms are not recorded in this repository.
- **Narration:** English, Mexican Spanish and other languages use the Kokoro v1.0 voice model (voice `af_heart`), run locally. Its licence is not recorded in the project files.

## Reviewer notes

### Minimum requirements from the brief

Ten of the eleven minimum requirements are met and were checked by running the code. One, generating missing assets with a GenAI image model, is implemented but has no live output. Missing-asset behavior was tested with offline placeholders and simulated provider responses.

| # | Requirement | Where to see it | Status |
| --- | --- | --- | --- |
| M1 | Brief in YAML or JSON, two or more products | `briefs/collection.yaml` (3 products); validation in `pipeline/schema.py` | Met |
| M2 | Target region and market | market block in the brief (Mexico, es-MX) | Met |
| M3 | Target audience | `audience` field (urban parents); a missing audience is rejected | Met |
| M4 | Campaign message | per-product message dictionary, English required | Met |
| M5 | Accept and reuse input assets | `pipeline/assets.py`; the Savia run reuses supplied artwork with zero provider attempts, recorded in the manifest | Met |
| M6 | Generate missing assets with a GenAI image model | `pipeline/providers.py` (OpenAI adapter, paid gate, retries, cache) | Partial: no live output yet |
| M7 | At least three aspect ratios | 1:1, 9:16, 16:9; a December 25 clean run produced 18 core PNGs | Met |
| M8 | Campaign message on the final posts | Separate English and Mexican Spanish exports, each with its localized campaign message; see `run/index.html` | Met; the product label stays English |
| M9 | Runs locally | see "Run from the repository root" | Met |
| M10 | Outputs organised by product and ratio | `outputs/<campaign>/<product>/<ratio>/<locale>.png` plus `manifest.json` with hashes | Met |
| M11 | README with run steps, example, decisions, limits | this README and `START_HERE.md` | Met |

One item a reviewer should know (music and voice rights are in [their own section](#music-and-voice-rights)):

- **M6, GenAI image generation: Partial.** The OpenAI adapter, its paid-request gate, retries and cache are implemented and tested with simulated responses. The demonstrated campaign exports use supplied artwork. Missing-asset behavior was tested with offline placeholders and simulated provider responses; live API image generation remains unverified.

### Beyond the brief: where to try each

- Creative Director interface (copy, logos, fonts, colours, layout, artwork, scene timing, music, checkpoints, restore): <https://enkaiinteractive.com/CAS/?workspace>
- Multi-language voice-over swapping (sessions by product, language and format; take comparison): <https://enkaiinteractive.com/CAS/?workspace&step=voice>
- Custom AI music: the flagship presentation plays an original track, "Botanical Awakening" (rights: [see below](#music-and-voice-rights)). Sound starts on the first click: <https://enkaiinteractive.com/CAS/lab/flagship.html>
- AI image to 3D model workflow (image-to-model examples, GLB previews, optimized-asset comparisons): <https://enkaiinteractive.com/CAS/features.html>, and the Material Lab at <https://enkaiinteractive.com/CAS/lab/>
- Immersive WebGL showcases: lemonlimey flagship (link above), [Bloom](https://enkaiinteractive.com/CAS/review89/s/CAS/bloom/r2.html?study=a&lang=en), [Citrus](https://enkaiinteractive.com/CAS/review89/s/r07.html?lang=en), [Casa Viva](https://enkaiinteractive.com/CAS/review89/s/casa82.html?experience=casa-viva&lang=en)
- Material Studio: the "Material studio" chapter of the lemonlimey flagship presentation, with its viewport controls. It is a chapter of the flagship page, not the separate Material Lab page.
- Studio (campaign gallery, review, export): <https://enkaiinteractive.com/CAS/> and locally via `START_HERE.md`.
- 48-placement arena: the "Creative Arena" control in the Studio workspace. A clean clone writes 48 arena PNGs under `outputs/arena`.

### Clean-clone run

On a fresh clone (Windows 11, Python 3.12.2, Node 24.12.0, npm 11.6.2): `pip install -r requirements.txt` exit 0; `python -m pipeline briefs/collection.yaml --resolve mock --export outputs` exit 0 with 18 core PNGs; `python -m pytest -q` 74 passed in 26.6 s; `npm ci --prefix frontend` exit 0 with 0 vulnerabilities; `python bootstrap.py --studio` exit 0; the preview served the gallery, three `?pitch=` routes and `run/index.html` with HTTP 200.

Not run: `npm run qa` and the Playwright browser install, macOS or Linux, and the live OpenAI example, which needs a key and permission. No paid request was made.
