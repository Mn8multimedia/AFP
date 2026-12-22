# Blender lab  /  A product still for the brief

This optional exercise prepares a still using an authorized model. Blender runs separately. The Savia examples ship with photographs and do not require Blender or a GPU.

### A simple lighting plan

```mermaid
flowchart TB
    R[Back light for the silhouette] --> P[Product on matte plinth]
    K[Large soft key at camera left] --> P
    F[White bounce at camera right] --> P
    C[Camera at label height] --> P
```

1. Start with a product model and label artwork you have permission to use. Keep the scene, textures and licensing notes in your own working folder.
2. Frame a square test still with room around the top, sides and base. Move the camera back and adjust focal length if the cap looks too large.
3. Rotate the key until the label is clear. Lift deep shadows with a white card. Add a narrow back light to separate a dark edge from the background.
4. Render a flattened PNG with a background. Check brand text at phone size. Keep the campaign headline out of the photo so the compositor can change it.
5. Copy the still under `assets/study_bottle/hero.png` in a private checkout. Copy the [collection brief](../../briefs/collection.yaml) to `briefs/study.yaml`. Give it a fresh campaign ID. Replace one product with the example below and retain at least one other product.

~~~yaml
  - id: study_bottle
    name: Botanical wash
    labels: {es-MX: Gel de baño botánico}
    asset: study_bottle/hero.png
    description: amber pump bottle on a stone plinth
    visual_style: soft side light and a neutral warm background
~~~

~~~sh
python -m pipeline briefs/study.yaml --resolve mock --export outputs
~~~

Inspect the manifest for **existing** source and the exact study file. If the test used a synthetic image, fix the path and repeat. Keep private source files and renders out of commits.

### Official references

[Download Blender](https://www.blender.org/download/) · [Camera framing](https://docs.blender.org/manual/en/latest/render/cameras.html) · [Light objects](https://docs.blender.org/manual/en/latest/render/lights/light_object.html) · [Art direction checks](art.md)

[CAS Wiki](README.md) · [Project overview](../../README.md) · [Start here](../../START_HERE.md)
