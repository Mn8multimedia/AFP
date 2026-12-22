# Creative Automation Studio

[**Open the live Studio**](https://enkaiinteractive.com/CAS/) · [Explore the illustrated walkthrough](https://enkaiinteractive.com/CAS/guide.html) · [Browse campaign exports](https://enkaiinteractive.com/CAS/run/index.html)

**One campaign brief. Three products. 18 localized social posts.** When a headline changes just before launch, which ads need another review? This proof of concept gives a creative team a way to rebuild the campaign, identify exactly what changed and hand the next revision to a teammate or AI agent.

[**Watch the 3:26 campaign walkthrough**](https://enkaiinteractive.com/CAS/studio89/presentation.mp4) · [Captions (VTT)](https://enkaiinteractive.com/CAS/studio89/presentation.vtt) · [Run the Studio locally](START_HERE.md#run-the-presentations) · [AI handoff](skills/campaign-review/SKILL.md) · [Technical guide](docs/wiki/README.md)

[![Savia Citrus campaign. A yellow spray bottle surrounded by lemon slices and water, with the headline “Freshly clean.”](frontend/public/citrus-hero.jpg)](https://enkaiinteractive.com/CAS/)

*Savia Citrus · Savia Bloom · Casa Viva*  
Created by Anthony Bonnet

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
