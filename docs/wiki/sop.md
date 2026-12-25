# Operating procedures  /  From intake to handoff

### 1  /  Intake

- Record the market, audience, campaign message, locales, product IDs and rights to each source. Use a fresh campaign ID for each experiment.
- Match the named product to the photo, label and physical geometry. Confirm which inputs may leave the machine.
- Validate the YAML before rendering. Choose mock for offline tests. Live calls require explicit authorization, credentials and a cost review.

### 2  /  Build and inspect

- Use the [setup guide](setup.md). Save the commands, revision, environment and manifest. Check provider attempts and failures separately from reused assets.
- For the supplied collection, expect 18 PNGs across three products, two languages and three ratios. Compare the dimensions and visible message with [the brief](../../briefs/collection.yaml).
- Check images for incorrect products, missing components, clipped copy and distorted packaging. A matching file hash confirms identity. A person still needs to review the image.
- Check gallery links, language switching, keyboard controls and narrow widths. Distinguish a simulated viewport from a physical device test.

### 3  /  Decide and iterate

```mermaid
flowchart LR
    A[Inspect export] --> B{Decision}
    B -->|Keep| C[Shortlist]
    B -->|Revise| D[Change one variable]
    D --> E[Render under a new ID]
    E --> A
    B -->|Skip| F[Record reason and hold]
```

Studio stores decisions locally in IndexedDB. Export the history before switching browsers or clearing data. Keep a separate review note for rationale. A Keep action is a shortlist choice. It does not authorize publication.

### 4  /  Hand off

| Include in a private review record | Check before sharing |
|---|---|
| Revision, command, brief ID, source hash | Confirm the receiver has access to the intended branch. |
| Product, language, ratio, dimensions, result path | Open the actual file and verify the product and message. |
| Decision, reason, limitation, next action | Exclude rejected outputs from the public gallery. |
| Measured bytes and test environment | Separate file size from speed, conversion and ROI claims. |

Before release, repeat setup from the intended revision, inspect all links and confirm the audience can reach the correct entry point. Keep credentials, original masters, raw logs, client examples and private tools out of the submission. Keep the previous verified revision available for recovery.

[CAS Wiki](README.md) · [Project overview](../../README.md) · [Start here](../../START_HERE.md)
