# ContractLens — Frontend UI

A production-ready frontend for ContractLens, an AI-powered contract risk analyser.

## Project structure

```
contractlens/
├── index.html       ← Landing page
├── upload.html      ← Upload page
├── results.html     ← Results / analysis page
├── css/
│   └── design.css   ← Shared design system (from DESIGN.md)
└── README.md
```

## How to run locally

### Option 1 — Python (recommended, no install needed)

```bash
cd contractlens
python3 -m http.server 3000
```

Then open: http://localhost:3000

### Option 2 — Node.js (npx)

```bash
cd contractlens
npx serve .
```

Then open the URL shown in the terminal.

### Option 3 — VS Code Live Server

Install the "Live Server" extension in VS Code, right-click `index.html`, and click "Open with Live Server".

## Pages

| Page | File | Description |
|---|---|---|
| Landing | index.html | Hero, how it works, who it's for, CTA |
| Upload | upload.html | Drag-drop PDF upload with animation |
| Results | results.html | Two-pane analysis: contract preview + risk cards |

## Design system

All colors, typography, spacing, and components are defined in `css/design.css`,
built directly from the DESIGN.md spec:

- **Primary**: Indigo (#3525cd)
- **Fonts**: Inter (body) + Geist (labels)
- **Risk colors**: Red (high) · Amber (medium) · Green (low)
- **Layout**: Max 1200px, 4px baseline grid

## Notes

- The results page uses mock data — wire it to your FastAPI backend to make it live
- The upload page simulates a 3.5s analysis delay before redirecting to results
- All pages are fully responsive (mobile stacks to single column)
