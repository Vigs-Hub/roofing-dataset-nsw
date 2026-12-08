# ROOFING DATASET NSW

**PRIVATE REPOSITORY — DO NOT MAKE PUBLIC.**

**`.ENV` IS PUSHED ON THIS PRIVATE REPO FOR TEAM USE.**  
**IF THIS REPO IS EVER MADE PUBLIC, ROTATE ALL KEYS IMMEDIATELY.**

---

## WHAT THIS IS

Local public-business roofing dataset for 4 NSW LGAs:

- Wollongong  
- Shellharbour  
- Shoalhaven (Nowra)  
- Wingecarribee (Southern Highlands)

**Deliverable:** one Google Sheet with tabs  
`Businesses` · `Area demand` · `Roof signals` · `Map pack` · `Notes`

**Owner:** Isuru · **Checker:** Neal · **Outreach:** Matt (engineer never contacts businesses)

---

## REPO NAME

Recommended / current remote name:

**`roofing-dataset-nsw`**

Keep the GitHub/GitLab repo **private** at all times.

---

## SECURITY

| Item | Rule |
|------|------|
| `.env` | **Committed on this private repo** so the team can run the pipeline |
| Repo visibility | **Must stay private** — contains API login, password, ABN GUID |
| `.env.example` | Template without real secrets |
| `output/` | Local run data — not committed |
| Service account JSON | Never commit |

**Do not make this repository public.** If it becomes public, rotate DataForSEO password, ABN GUID, and any Places keys immediately.

---

## QUICK START

See **[USAGE.md](./USAGE.md)** for full commands.

```bash
cd "/path/to/roofing-dataset-nsw"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# .env is already in the private repo — pull to get secrets
git pull
# or start from template if missing:
cp .env.example .env
```

---

## PROJECT RULES

- Public business data only  
- No homeowner personal data  
- No bought lists  
- DataForSEO (approved group account) + ABN Lookup  
- Google Places official API as backup only  
- Every Sheet row needs `source_link` + `collection_date`  
- Neal spot-checks 20 rows before done  

---

## STRUCTURE

```
config/           # areas + search terms ([AREA]/[TRADE])
data/processed/   # suburb list driver
scripts/          # collection pipeline
sheet_templates/  # Google Sheet column headers
output/           # local run CSVs (gitignored)
app.py            # Streamlit demo UI
.env.example      # env template
.env              # secrets (PRIVATE REPO ONLY — pushed for team)
```

---

## DOCS

- **USAGE.md** — install, env, run commands, pipeline order  
- **notes/METHOD.txt** — method + gaps  
- **notes/STATUS.txt** — progress  

---

## LICENSE / ACCESS

Internal VIGS / Primeline use only. **Private repo. No public access.**
