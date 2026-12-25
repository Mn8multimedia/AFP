# How the campaign is built

### Source selection

```mermaid
flowchart TD
    A[Campaign YAML] --> B[Validate fields and IDs]
    B --> C{Local input available?}
    C -->|Yes| D[Reuse photograph]
    C -->|No| E{Matching cached result?}
    E -->|Yes| F[Read cache]
    E -->|No| G{Chosen provider}
    G -->|Mock| H[Synthetic fixture]
    G -->|Authorized live request| I[OpenAI image adapter]
    I -->|Error| X[Stop and report failure]
    D --> J[Compose localized copy]
    F --> J
    H --> J
    I -->|Success| J
    J --> K[PNG files and manifest]
    K --> L[Visual review]
```

The product ID and the brief’s asset path establish identity. The ratio determines layout. A square photograph alone cannot tell the resolver which product it depicts.

### Tool calls and artifacts

| Step | Entry point | Evidence |
|---|---|---|
| Validate | [schema.py](../../pipeline/schema.py) | Product IDs, market, audience and messages |
| Resolve | [assets.py](../../pipeline/assets.py) | Explicit asset, then product hero candidates, cache and provider |
| Request | [providers.py](../../pipeline/providers.py) | Chosen provider and attempts. No silent substitution on a failed live request. |
| Compose | [compose.py](../../pipeline/compose.py) | Locale label, message, pixel dimensions and exported path |
| Build demo | [demo.py](../../pipeline/demo.py) | Supplied campaign plus separate temporary mock runs |
| Build review placements | [arena.py](../../pipeline/arena.py) and [pitch.py](../../pipeline/pitch.py) | Layouts, file hashes and verified gallery index |
| Review | [pitch.tsx](../../frontend/pitch.tsx) | Browser-local decisions and exported history |

### Two output sets

```mermaid
flowchart LR
    A[Collection brief] --> B[Core export]
    A --> C[Studio presentation]
    B --> D[3 ratios x 3 products x 2 languages]
    D --> E[18 PNG posts]
    C --> F[8 placements x 3 products x 2 languages]
    F --> G[48 cards with PNG and WebP]
```

The two sets overlap in format. Count them separately. The core posts have visible messages. Google display uses separate copy. The Studio website banner is 2400 × 800. The 1200 × 628 placements have an exact ratio of 300:157, approximately 1.91:1.

Trace one result from [collection.yaml](../../briefs/collection.yaml) through the manifest to `outputs/spring_refresh_2027/hibiscus_wash/9x16/es-MX.png`. Compare the product ID, translated label, file dimensions and final text against the brief.

[CAS Wiki](README.md) · [Project overview](../../README.md) · [Start here](../../START_HERE.md)
