# Profile project illustrations

The profile uses self-hosted animated GIFs and matching PNG posters. These are
schematic illustrations of each project's subject, not application recordings,
live telemetry, or benchmark plots. The original SVG cards remain in the root as
historical assets and are no longer used by the featured section.

Each loop lasts six seconds. Text stays fixed; only the illustration moves. A
single colour palette is shared across all frames to prevent flicker. The profile
uses `<picture>` to select the PNG when reduced motion is preferred. Cards use a
fixed display width with GitHub's image max-width, so they wrap to a single column
on narrow screens instead of shrinking into two unreadable columns.

Project summaries and technologies come from the public repository READMEs listed
in `sources.json`. Metrics are kept in the underlying repositories where their
experimental context is available. Satellite telemetry is labeled in development:
the repository currently contains the data loader, LSTM autoencoder, and threshold
code, with the complete training/evaluation workflow still to come. FlightOps is
labeled private and links to its existing public profile overview.

The public profile also links the two earlier gesture repositories under project
lineage rather than presenting them as unrelated new systems. Private project
repositories are not exposed or made public.

## Regenerate

Requires Python 3.10+ and Pillow (`python3 -m pip install Pillow`). From the repo root:

```bash
python3 tools/render_project_cards.py
```

The renderer uses DM Sans and DM Mono when installed, falling back to DejaVu Sans.
To use an explicit directory containing DejaVuSans.ttf, DejaVuSans-Bold.ttf, and
DejaVuSansMono.ttf:

```bash
python3 tools/render_project_cards.py --fonts /usr/share/fonts/truetype/dejavu
```

The renderer writes the GIFs, posters, manifest, and gallery markup. It does not
call model APIs, collect analytics, fetch external images, or run project models.
