---
name: campaign-review
description: Reproduce Savia exports, change one brief input and compare the results with a recorded baseline.
---

## First receipt

Follow START_HERE.md in a clean checkout. Log the revision, environment, elapsed setup time and first failed command. Record whether a reviewer can reach a finished image from the README alone. Omit secrets and personal paths.

## Compare an editorial change

Run the README collection command. Copy briefs/collection.yaml to briefs/trial.yaml, change campaign_id to spring_trial and change only the English message to “A little sunshine, every day.” Keep all three product IDs and input paths. Run from the root.

    python -m pipeline briefs/trial.yaml --resolve mock --export outputs

Compare outputs/spring_trial/index.html with outputs/spring_refresh_2027/index.html. Verify identical source hashes, three reused assets, zero generation attempts and 18 PNGs per run. Check that English copy changed and Spanish stayed identical. Inspect names, punctuation, line breaks, crop and logo at phone size. The curated presentation has its own snapshot and does not update from a trial CLI export.

## Review and repeat

Pair each revision with its baseline by product ID, locale and ratio. Mark Keep, Revise or Skip with one visible reason. For each Revise, change one variable and repeat with a fresh ID. Lead with the strongest readable result, then show the rejected comparison and the reason. Save the commands, manifest paths and selected filenames.

Use the Addendum logs for mock cache behavior. Count supplied, synthetic and live outputs separately. Record unavailable evidence as unverified. Do not invoke a paid service during an offline review.

## Hand off a revision to another agent

Save a copy of the following note beside the private run files. Include both briefs and manifests, the PNGs under review and the original inputs or authorized access to them. Use paths relative to the shared workspace. Keep secrets and client material out of the repository.

~~~text
Campaign and market
Source commit, Python and Pillow versions, fonts
Baseline brief, command and manifest
Trial brief, command and manifest
Product ID / locale / ratio / output path
Decision and visible reason
One requested change
What must stay unchanged
Checks completed and open questions
Next owner and approval status
~~~

For the separate Studio gallery, export the browser's review history before changing devices. Attach it with the rationale for each decision. Gallery history does not automatically follow a CLI trial.

### Prompt for the next agent

> Read the handoff note, both briefs and the linked manifests. Verify the inputs and report anything missing before rendering. Select one Revise item and state what must stay unchanged. Copy the trial brief under a new campaign ID and change only the requested variable. Use the offline mock path. Compare the outputs with the prior run by product, locale and ratio. Report unexpected differences, the new manifest path and the next visual check. Preserve previous runs and leave publication to the human reviewer.

### Check the English headline exercise

Compare the two manifests in the same environment. Match assets by product and compare their source hashes. Within each product, match outputs by locale and ratio and compare each recorded SHA-256 with its PNG. Expect nine different English PNGs and nine identical Mexican Spanish PNGs. Different fonts or rendering libraries can change pixels, so investigate unexpected differences before attributing them to copy. A matching hash establishes that the file is unchanged. It cannot tell you whether the copy reads well.
