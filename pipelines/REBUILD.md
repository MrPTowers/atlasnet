# Rebuilding the primary-source files

Everything below is rebuilt in this repo from public sources, so the published artifact never carries files nobody here produced or read (issue #1). Downloads go to `raw/` (git-ignored); outputs go to a staging site folder `raw/stage/` first, and are copied into `site/` only after the comparisons below pass. Commands run from the repo root with a Python that has shapely, numpy, pillow and openpyxl.

## 1. Downloads (Natural Earth, public domain)

```
mkdir -p raw/ne && cd raw/ne
G=https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson
for f in ne_50m_admin_0_countries ne_50m_admin_0_breakaway_disputed_areas ne_10m_admin_0_countries ne_10m_admin_0_disputed_areas ne_10m_admin_1_states_provinces ne_10m_populated_places_simple; do curl -sSfLO $G/$f.geojson; done
curl -sSfLO https://naciscdn.org/naturalearth/10m/raster/GRAY_HR_SR_W.zip && unzip -o GRAY_HR_SR_W.zip
curl -sSfL -o us_counties_fips.geojson https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json   # US Census counties (Puerto Rico regions)
cd ../..
```

## 2. Map

```
python pipelines/map/build_countries.py raw/ne/ne_50m_admin_0_countries.geojson raw/ne/ne_50m_admin_0_breakaway_disputed_areas.geojson raw/stage/data/countries.json
python pipelines/map/build_borders10.py raw/ne/ne_10m_admin_0_countries.geojson raw/ne/ne_10m_admin_0_disputed_areas.geojson raw/stage
python pipelines/map/build_tiles.py raw/ne/GRAY_HR_SR_W.tif raw/stage
python pipelines/map/build_boot_image.py raw/ne/GRAY_HR_SR_W.tif raw/stage
python pipelines/map/build_places_lists.py raw/ne/ne_10m_populated_places_simple.geojson raw/stage
python -m pipelines.map.build_regions_all raw/ne/ne_10m_admin_1_states_provinces.geojson raw/ne/us_counties_fips.geojson raw/stage <ISO3,ISO3,... the region files to build>
```

Then run `python pipelines/elections/add_regions.py raw/shapes [site dir]`: it adds the regions Natural Earth lacks (its docstring lists the downloads).

`build_regions_all` keeps a region's previous fallback id (`<ISO3>-<n>`) when its name is unchanged, so election and conflict data keep pointing at it.

## 3. Coats of arms and capitals (Wikidata, Wikimedia Commons)

```
python pipelines/heraldry/fetch.py raw/stage/data/countries.json        # manifest.json, gaps.md, raw/ thumbnails (~10 min, rate-limited)
cd pipelines/heraldry && python greyscale.py raw grey
python -c "import build_site as B; B.build('grey','manifest.json','../../raw/stage/data/countries.json','../../raw/stage/img/arms','../../raw/stage/data/arms.json')"
cd ../map && python -c "import places as M; M.build('../../raw/stage/data/countries.json','../heraldry/manifest.json','helper_out/seats.json','../../raw/stage/data/capitals.json','../../raw/capitals_wikidata.json')"
cd ../..   # capitals: Wikidata P36 (fresh query; delete raw/capitals_wikidata.json to requery); seats of government from map/helper_out/seats.json
```

Every arms sheet is looked at before publishing (the licence and author of each emblem are in arms.json).

## 4. Economy

```
python pipelines/economy/imf_fetch.py           # IMF WEO from api.imf.org (www.imf.org refuses this network)
python pipelines/economy/econ_fetch.py          # World Bank, BIS, ILO, FX, ratings, Comtrade reference lists into raw/econ/raw
python pipelines/economy/comtrade.py            # trade totals per reporter (~15 min)
ECON_OUT=raw/stage/data/economy.json python pipelines/economy/econ_build.py
python pipelines/economy/mil_merge.py raw/stage/data/economy.json
```

IMF figures and forecasts come from the IMF's SDMX API (api.imf.org); econ_fetch.py no longer asks www.imf.org, which refuses this network. Comtrade throttles: rerun comtrade.py until no reporter is missing. Policy rates come from BIS only (the helper-researched rates are not carried over), and nothing is carried over from a previous economy.json unless `ECON_PREV` is set.

## 5. Check, then copy into site/

Compare each staged file with the current one (names, ids, region ids, pixel differences) before copying. Research files (politics, elections, alliances, conflicts, election calendar) are not rebuilt here: they are redone with new helpers, one area at a time.
