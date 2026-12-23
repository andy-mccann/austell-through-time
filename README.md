# austell-through-time

## Austell Through Time

A journal of Austell, Georgia. The atlas pairs the 1923 Sanborn map with two 1955 aerial photographs, 2023 imagery and a 2024 satellite layer. The journal includes three history articles and the short story *Before Seven*.

### Run locally

The complete site lives in `dist/`. Run these commands from a checkout of this repository.

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Open [the journal](http://127.0.0.1:8000/) or [the atlas](http://127.0.0.1:8000/atlas.html). Use HTTP for testing. The original atlas has a link fallback for standalone files opened with `file:`. A local static server uses the .html names.

### Edit and check

The standard library Python script reads the published text, image references and source list in `dist/`. Edit `build.py` for the shared journal template, navigation and homepage. Edit `dist/lithia.json`, `dist/bell.txt`, `dist/tracks.txt`, `dist/sources.json` or `dist/clyde.json` for published article content. Regeneration rewrites the journal HTML and search index. Keep the downloadable PDFs in sync separately. The atlas uses `atlas-main.html` to generate `dist/atlas.html`, scripts, styles and layers under `dist/atlas/`. Keep those files and all assets when rebuilding.

```sh
python3 build.py
python3 tests/validate.py
git diff --stat
```

Validation uses Python 3.10+ and Node.js 20+ with no packages to install. It checks links, anchors, local map layers, font references, search results and a clean rebuild in a temporary directory. It also tests the atlas with simulated pointer, zoom, keyboard and wheel events at nine sizes. Run the checks before committing. Review the diff including generated outputs. Never place drafts, credentials or unpublished research in this public repository.

For a browser check, search for Clyde, open the story and PDF, visit all five map sheets and follow the atlas link. At minimum zoom, drag horizontally and vertically on each side of the divider. The marker and layers should move together. Drag the divider to change the split without moving the map. Check Blend, Single, reset and expanded view on a narrow screen.

### Cloudflare Pages

| Setting | Value |
| --- | --- |
| Production branch | `main` |
| Root directory | Repository root |
| Framework preset | None |
| Build command | `python3 build.py && python3 tests/validate.py` |
| Build output directory | `dist` |

No application secrets, database, external font service or JavaScript package manager are required. Only deploy `dist/`. Confirm the homepage and the clean paths `/lithia`, `/share`, `/atlas`, `/maps#four`, `/bell`, `/tracks` and `/before-seven` in a preview, along with existing .html links. See [Cloudflare Pages static HTML](https://developers.cloudflare.com/pages/framework-guides/deploy-anything/).

### Recovery and credits

The [`sites-v4`](https://github.com/andy-mccann/austell-through-the-years/tree/sites-v4) tag preserves the production baseline before the panning change at [commit 84d3cee05e](https://github.com/andy-mccann/austell-through-the-years/commit/84d3cee05e7c3626d6fc63648ab3b0a5ecf3d55be90cadab85990eaa6aeb01b4). From the original repository, to inspect the original without changing your working files, run `git worktree add --detach ../austell-baseline 84d3cee05e7c3626d6fc63648ab3b0a5ecf3d55be90cadab85990eaa6aeb01b4`.

The optional satellite view requests tiles from `tiles.maps.eox.at`. EOxCloudless by EOX IT Services GmbH contains modified Copernicus Sentinel data 2024, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The other four layers, Sanborn sheets, photos, fonts, search index and PDFs ship with the site. External references and the rail camera link need a network connection. Preserve the article and [atlas credits](dist/atlas.html#sources), including University of Georgia Libraries, Digital Library of Georgia, the Sanborn Map Company, federal aerial photography, USDA NAIP and USGS. Font licenses are in `dist/*-license.txt`. Individual works retain their respective rights and attribution requirements.