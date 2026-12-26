# Town Environmental Health

A photoreal 3D Earth that flies to a US town and shows its environmental health: air, water, industry, natural waterways, health of the people, and proposed projects. The pilot town is Meridian, Mississippi.

## Open it

Website: **https://kenshombala.github.io/neighborhood-environmental-health/**

Or download `index.html` and double-click it. It opens in Chrome and needs an internet connection. Search for **Meridian, MS**.

- **Pipeline story, 2 minutes** (the Explore button on the Meridian page): a narrated flight along the real Mississippi Crossing pipeline route, then the federal report pages with the key numbers highlighted.
- **Sierra Club guided tour, 80 seconds** (home screen): a narrated flight around the US, plus a list of 20 projects to explore one by one. Facts come from the Sierra Club's public pages, a court petition, its tax filing and news. It is a selection, pins are approximate, and it is not made or endorsed by the Sierra Club.
- **Picking a project** opens its nearest town. Explore there tells the project story. San Antonio, Texas is built out as a second town.
- **Earth Home**: returns to the opening screen from anywhere.
- **45-second tour** (Water quality, Details): the town's creeks, then the report pages. No voice.
- **Explore** (top of a town page): a short tour of the new project near that town. San Antonio's is narrated (74 seconds), with aerial pictures of the two actual sites from Esri World Imagery, November and December 2025. The other towns have captions.
- **Industry and new projects**: every town's industry block lists the new projects nearby inside its drop-down.
- **Air quality projections** (Health block, Meridian): a 76-second narrated video. Asthma and smoking from CDC PLACES, tons from the federal report, multiplied by 10 for ten years.
- **Projected effects, next 5 to 10 years** (Health block, Meridian and San Antonio): yearly amounts from permits or the federal report, multiplied by 5 and 10. It says where no health projection has been published.
- **Pictures in the narrated tours**: `PICS` and `SHOTS` in `index.html`. Construction photos are from FERC compliance monitoring reports on the Cumberland Project in Tennessee, built by the same company, Tennessee Gas Pipeline (20250925-3091, 20251110-3028, 20260120-3019, 20260120-3048, 20260225-3013). The Bears Ears and Arctic Refuge photos are from the U.S. Geological Survey (public domain). Aerials are Esri World Imagery. A picture of a different pipeline says "Example" on screen.

## What is here

| Folder or file | What it is |
|---|---|
| `index.html` | The whole app in one file, sound and report pages included. The website shows this file. Edit this one. |
| `narration/` | Recordings, scripts, sentence timings and the scripts that made them (computer voice, Kokoro) |
| `map-tools/` | The pipeline route as map points, and the scripts that read it from the federal maps and made the satellite pictures |
| `in-app-copy/` | Builds the copy that runs beside the Claude chat with saved data. `build.py` explains how. |

Most scripts in `map-tools/` and `narration/` were written for one-time use. They still point to temporary folders, so change those paths before running them again.

## Sources

- Final environmental impact statement, FERC, June 26, 2026: [FERC eLibrary 20260626-3002](https://elibrary.ferc.gov/eLibrary/filelist?accession_num=20260626-3002). The PDFs are not stored here because they are large.
- Company application, June 30, 2025: [FERC eLibrary 20250630-5152](https://elibrary.ferc.gov/eLibrary/filelist?accession_num=20250630-5152)
- Live data: EPA AirNow, EPA water and facility records, CDC PLACES, US Census, Open-Meteo
- Satellite pictures in the in-app copy: contains modified Copernicus Sentinel data 2025. Earth picture: NASA Blue Marble. The main file loads Esri World Imagery.

## Good to know

- FERC staff conclude the pipeline's air effects would be minor and within federal limits. Keep that visible in any public version.
- The example route through town (project Details, "Try an example route") is made up. The real line passes about 2 miles outside the Meridian city limits.
- Open-Meteo is free for non-commercial use only. Check its terms and Esri's before any commercial launch.
