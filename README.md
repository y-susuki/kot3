# KOT3 — Hugo Blox Academic


Website for **Koopman Operator Theory: Fundamentals, Approximations and Applications 3**, held December 11–13, 2026 at Kyoto University.

Published site: <https://y-susuki.github.io/kot3/>

The site uses the official [Hugo Blox Academic CV](https://github.com/HugoBlox/hugo-theme-academic-cv) template and keeps its content in Markdown/YAML.

## Requirements

- Hugo Extended 0.162.0 or newer
- Go 1.19 or newer
- Node.js 22 or newer
- pnpm

## Local preview

```bash
pnpm install
pnpm dev
```

Open <http://localhost:1313/>.

## Production build

```bash
pnpm build
```

The generated static site is written to `dist/`.

## Editing content

- `content/_index.md` — homepage sections, dates, venue, sponsors, and contact information
- `data/authors/*.yaml` — organizing committee profiles
- `config/_default/menus.yaml` — navigation
- `config/_default/params.yaml` — identity, colors, header, and footer
- `assets/css/custom.css` — KOT3 visual customization
- `assets/media/sharing.png` — social sharing image

## Participant list

The Participants section and separate PDF use the same roster in
`data/participants.json`. The list includes every named row on the supplied
workbook's `registration data` sheet, including participants without a presentation.
Only the Name and Affiliation columns are published. Original wording is preserved;
whitespace is normalized. Family-name-first entries `ZHU QINGYING` and
`YAMAMOTO Taichi` have explicit sorting rules.

To refresh from a new workbook, run `scripts/build_participants.py` with Python
and the `openpyxl` and `reportlab` packages. In the Codex desktop environment:

```bash
/Users/yoshihiko.susuki/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 scripts/build_participants.py /path/to/workbook.xlsx --edition "November 28, 2026"
```

The script uses the bundled DejaVu fonts and writes the shared roster and PDF
in `output/pdf/KOT3_participants.pdf`. The PDF is not published on the website.
Review source names and affiliations,
PDF pagination, and the site's participant search before publishing.

Hugo Blox configuration is pinned in `go.mod`, `go.sum`, and `hugoblox.yaml`.

Pushes to `main` are built and deployed automatically with GitHub Actions.
