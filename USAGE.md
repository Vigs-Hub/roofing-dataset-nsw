# USAGE — ROOFING DATASET NSW

**PRIVATE PROJECT — DO NOT MAKE PUBLIC.**  
**`.ENV` IS PUSHED ON THIS PRIVATE REPO FOR TEAM USE.**

---

## 1. SETUP

```bash
cd "/Users/isuruudantha/Documents/VIGS/Projects/17- Roofing data set"
git pull
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Always activate the venv before running scripts:

```bash
source .venv/bin/activate
```

Or call the venv Python directly:

```bash
.venv/bin/python scripts/search_businesses.py --limit-suburbs 1
```

---

## 2. ENVIRONMENT (PRIVATE REPO)

`.env` is tracked in this **private** repository so teammates can run the pipeline after `git pull`.

If `.env` is missing locally:

```bash
cp .env.example .env
# then fill values, or restore from the private remote
```

| Variable | Required | Notes |
|----------|----------|--------|
| `ABN_GUID` | Yes (Step 3) | From ABR email after web-services registration |
| `DATAFORSEO_LOGIN` | Yes (Step 2) | Group account login |
| `DATAFORSEO_PASSWORD` | Yes (Step 2) | From DataForSEO “Send by e-mail” |
| `DATAFORSEO_SPEND_CAP_USD` | Yes | Confirm with Neal |
| `GOOGLE_PLACES_API_KEY` | Optional | Backup only |
| `GOOGLE_PLACES_SPEND_CAP_USD` | Optional | Confirm with Neal |
| `GOOGLE_SHEETS_CREDENTIALS` | Optional | Auto-upload path |
| `GOOGLE_SHEET_ID` | Optional | Sheet ID from URL |

**Never make this repository public while `.env` contains secrets.**  
Template without secrets: `.env.example`

---

## 3. SUBURB LIST + SHEET BUNDLE

```bash
source .venv/bin/activate
python scripts/build_suburb_list.py
python scripts/init_sheet_bundle.py
```

- Suburb driver → `data/processed/suburb_list.csv`  
- Import bundle → `output/sheet_bundle_YYYY-MM-DD/`  
  Import into one Google Sheet as tabs:  
  `Businesses` · `Area demand` · `Roof signals` · `Map pack` · `Notes`

---

## 4. FIND ROOFERS (STEP 2)

Smoke test (1 suburb, 5 search terms):

```bash
source .venv/bin/activate
python scripts/search_businesses.py --limit-suburbs 1
```

One LGA:

```bash
python scripts/search_businesses.py --lga Wollongong
python scripts/search_businesses.py --lga Shellharbour
python scripts/search_businesses.py --lga Shoalhaven
python scripts/search_businesses.py --lga Wingecarribee
```

Full run (all suburbs — uses DataForSEO credit):

```bash
python scripts/search_businesses.py
```

Google Places backup:

```bash
python scripts/search_businesses.py --provider places --limit-suburbs 1
```

Output: `output/businesses_raw_YYYY-MM-DD.csv`

---

## 5. FILTER NON-ROOFERS

```bash
source .venv/bin/activate
python scripts/filter_non_roofers.py --input output/businesses_raw_YYYY-MM-DD.csv
```

Outputs:
- `output/businesses_filtered_YYYY-MM-DD.csv`
- `output/businesses_dropped_YYYY-MM-DD.csv`

---

## 6. ABN ENRICH (STEP 3A)

Needs `ABN_GUID` in `.env`.

Smoke (5 rows):

```bash
source .venv/bin/activate
python scripts/enrich_abn.py --input output/businesses_raw_YYYY-MM-DD.csv --limit 5
```

Full filtered list:

```bash
python scripts/enrich_abn.py --input output/businesses_filtered_YYYY-MM-DD.csv
```

Output: `output/businesses_abn_YYYY-MM-DD.csv`

---

## 7. MAP PACK (STEP 6)

```bash
source .venv/bin/activate
python scripts/map_pack.py
```

Output: `output/map_pack_YYYY-MM-DD.csv`

---

## 8. DEMO UI

```bash
source .venv/bin/activate
streamlit run app.py
```

Open: http://localhost:8501  

No server deploy required for this task.

---

## 9. SUGGESTED PIPELINE ORDER

1. `git pull` (gets `.env` from private repo)  
2. `build_suburb_list.py` + `init_sheet_bundle.py`  
3. Confirm DataForSEO spend cap with Neal  
4. `search_businesses.py` (LGA-by-LGA or full)  
5. `filter_non_roofers.py`  
6. `enrich_abn.py`  
7. Area demand + Roof signals (ABS / DA / BOM)  
8. `map_pack.py`  
9. Import CSVs into private Google Sheet  
10. Share Sheet with Neal for 20-row spot check  

---

## 10. CONFIG FOR REUSE

Change area/trade in:

```text
config/areas.yaml
```

Then rebuild suburb list and re-run searches.

---

## 11. GIT SAFETY

```bash
git status
# .env is intentionally tracked on this PRIVATE repo
```

Keep remote **private**. Repo name: **`roofing-dataset-nsw`**.  
If the repo is ever made public → rotate all keys in `.env` immediately.
