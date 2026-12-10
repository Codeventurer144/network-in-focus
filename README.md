# Network in Focus

A five-page, 16:9 D3.js analytics report built from a professional connections export. Blue and neutral report styling, native SVG charts, linked slicers, and landscape PDF output. No deployment has been configured.

## Open the report

Download the repository ZIP, extract it, then open `index.html` in Chrome or Edge. All dependencies and aggregate data are bundled: no server, API key, build step, or internet connection is required. Use Full screen for a report-only view.

The pages are Overview, Geography, Professional Mix, Network Graph, and Network Tree. The graph uses `d3.forceSimulation`; the radial hierarchy uses `d3.tree` and `d3.linkRadial`. Country shading uses `d3.geoNaturalEarth1`.

## Filters

Period, Geography, Seniority, Function, Company, and Location evidence filter the same dataset across every page. Clicking bars, countries, treemap tiles, graph nodes or tree branches also filters the report. Reset restores the unfiltered snapshot. The follower metric is the owner's independently observed profile total and does not change with connection filters.

## Snapshot dates and coverage

- 2,362 connection records, through 29 November 2026.
- 2,188 records include a profile link; 174 contain only a connection date.
- 2,059 include an employer; 2,069 include a title; 66 include an email address.
- 2,560 followers observed on 10 December 2026 in the owner's follower view.
- Location evidence supports 469 records across 55 countries: 147 reported and 322 estimated. The remaining 1,893 stay Unknown. This is an incomplete, non-random subset, not a representative estimate of the whole network's geography.

## Interpretation

Seniority is estimated from the exported job title using the category names in the [published seniority reference](https://learn.microsoft.com/en-us/linkedin/shared/references/reference-tables/seniority-codes) and the definitions in the [targeting guide](https://business.linkedin.com/content/dam/lem/business/fr/advertise/ads/brand-awareness/linkedin-targeting-guide.pdf). These estimates are not official member labels. Unclear titles stay Unknown. Generic professional titles use an Entry-level estimate; this should not be read as evidence of an individual's years of experience or management responsibilities.

Professional functions are deterministic groups of exported title keywords, not independently verified job functions. The title and employer data were not refreshed or verified. Only geography, the seniority taxonomy and the owner's follower count were researched for this dashboard.

Reported geography comes from the previously saved, sourced profile research dated 30 November to 2 December 2026 and limited public profile extracts checked on 10 December. It is not a live location verification of every member. Estimated geography uses professional or educational location cues, company base evidence, or explicit place names in exported employer labels. It does not assert residence or nationality. Language and personal names are not used to assign countries. Conflicting multi-country markets are left Unknown.

The map includes all supported country associations, including point markers for Singapore and Hong Kong, which are absent from the bundled low-resolution country polygons. Grey countries lack location evidence in the selected records. Unknown records are included in the coverage donut and excluded from the geographic shading. The map is descriptive; boundaries are a visualization convenience.

The force graph connects companies to professional functions represented among the owner's connections. It shows the 38 most represented named employers in the current selection. Edges do **not** assert that other people know one another. Side charts show all connections in the current selection. The tidy tree groups the complete selected dataset by function and then estimated seniority. Leadership means Owner, Partner, CxO, VP, Director or Manager; it is a title-based grouping, not a verified measure of buying authority.

Company labels are trimmed and normalized for case and repeated whitespace. Freelance and self-employment variants are grouped as Independent / Freelance and excluded from the Companies KPI. Missing labels remain Unknown. No fuzzy company merges are applied.

## Privacy

`data/network.js` and `data/network.json` contain aggregate cells only. No member names, profile URLs or email addresses are included. Individual-level source records, research files and a location audit remain in `.private/`, which is excluded from version control. A future public deployment would expose aggregate cells and employer labels to visitors; review that dataset before publishing. Filters provide exploration, not access control. This repository is private and has no Pages configuration or deployment workflow.

## PDF and video

For the current view, choose Export PDF, then Save as PDF in your browser's print dialog, with landscape orientation, background graphics on, and browser headers and footers off. The included print stylesheet uses a 1600 × 900 px page.

To reproduce all five unfiltered pages and 3200 × 1800 PNGs:

```bash
python -m pip install -r requirements.txt
python -m playwright install chromium
python scripts/export_report.py
```

The script writes `exports/My-Professional-Network.pdf` and five individual page PDFs. Run `python scripts/make_video.py` after exporting to create a 40-second, 1920 × 1080 landscape MP4. FFmpeg must be installed. The PDF is suitable for a document carousel; the MP4 is the video version.

## Refresh private input

The existing aggregate report opens without any private input. To rebuild the dataset, place the private source JSON at `.private/connections.json` with `headers` and `rows` arrays in the original export column order. The builder optionally reads the two prior research registers named in `scripts/build_data.py`. Run `python scripts/build_data.py` and then export again. Never commit `.private/`.

## Manual publishing later

No publishing action has been taken. To work locally, download and open the files as described above. If you later want an online dashboard, first decide which aggregate data to expose and whether interactive access should be private. A private GitHub repository alone does not make a deployed static dashboard private. Choose the hosting and access settings together before uploading anything to a hosting service.

## Dependencies and sources

- D3.js 7.9.0, bundled from [the official npm package](https://www.npmjs.com/package/d3), ISC license. The license is included in `vendor/D3-LICENSE`.
- Low-resolution world GeoJSON: [D3 Graph Gallery world dataset](https://github.com/holtzy/D3-graph-gallery/blob/master/DATA/world.geojson), used for geographic outlines. Country data is not obtained from the map file.
- Source connection export: owner-provided CSV uploaded 30 November 2026.
- Previous location evidence: owner-saved research registers dated 30 November and 2 December 2026. Identifying details and source URLs remain in the private audit.
- New work-association evidence: [Interstate Equities team](https://interstateequities.com/team/) and [Blackberry Events team and operating address](https://blackberryevents.rs/o-nama/), accessed 10 December 2026.

Validation includes total reconciliation, cross-filter checks, all five chart pages, empty selections, vector PDF page counts and visual inspection.
