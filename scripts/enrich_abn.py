#!/usr/bin/env python3
"""Step 3a — ABN Lookup by business name (ABR web services)."""

from __future__ import annotations

import argparse
import csv
import re
import time
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

import requests

from common import OUTPUT, env_required, load_env, today, write_csv
from search_businesses import BUSINESS_FIELDS

NS = {"abr": "http://abr.business.gov.au/ABRXMLSearch/"}
BASE = "https://abr.business.gov.au/abrxmlsearch/AbrXmlSearch.asmx"


def clean_business_name(name: str) -> str:
    """Strip suburb/postcode/noise so ABR name search matches better."""
    cleaned = name.strip()
    cleaned = re.sub(r"\bNSW\b.*$", "", cleaned, flags=re.I)
    cleaned = re.sub(r"\b2\d{3}\b", "", cleaned)  # postcodes
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip(" -|,")
    return cleaned or name.strip()


def abr_search_by_name(name: str, guid: str) -> dict[str, str]:
    url = f"{BASE}/ABRSearchByNameAdvancedSimpleProtocol2017"
    params = {
        "name": clean_business_name(name),
        "postcode": "",
        "legalName": "Y",
        "tradingName": "Y",
        "businessName": "Y",
        "activeABNsOnly": "Y",
        "NSW": "Y",
        "SA": "N",
        "ACT": "N",
        "VIC": "N",
        "WA": "N",
        "NT": "N",
        "QLD": "N",
        "TAS": "N",
        "authenticationGuid": guid,
        "searchWidth": "Typical",
        "minimumScore": "80",
        "maxSearchResults": "5",
    }
    resp = requests.get(url, params=params, timeout=60)
    resp.raise_for_status()
    root = ET.fromstring(resp.text)
    result = root.find(".//abr:searchResultsList/abr:searchResultsRecord", NS)
    if result is None:
        return {}
    abn = (result.findtext("abr:ABN/abr:identifierValue", default="", namespaces=NS) or "").strip()
    status = (result.findtext("abr:ABN/abr:identifierStatus", default="", namespaces=NS) or "").strip()
    if not abn:
        return {}
    details = abr_details_by_abn(abn, guid)
    details.update({"abn": abn, "abn_status": status or details.get("abn_status", "")})
    return details


def abr_details_by_abn(abn: str, guid: str) -> dict[str, str]:
    url = f"{BASE}/SearchByABNv202001"
    params = {
        "searchString": abn,
        "includeHistoricalDetails": "Y",
        "authenticationGuid": guid,
    }
    resp = requests.get(url, params=params, timeout=60)
    resp.raise_for_status()
    root = ET.fromstring(resp.text)
    entity = root.find(".//abr:businessEntity202001", NS)
    if entity is None:
        entity = root.find(".//abr:businessEntity", NS)
    if entity is None:
        return {}

    entity_type = (
        entity.findtext("abr:entityType/abr:entityDescription", default="", namespaces=NS) or ""
    ).strip()
    status = (
        entity.findtext("abr:entityStatus/abr:entityStatusCode", default="", namespaces=NS) or ""
    ).strip()
    start = (
        entity.findtext("abr:entityStatus/abr:effectiveFrom", default="", namespaces=NS) or ""
    ).strip()
    gst = (
        entity.findtext("abr:goodsAndServicesTax/abr:effectiveFrom", default="", namespaces=NS) or ""
    ).strip()

    years = ""
    if start:
        try:
            y, m, d = [int(x) for x in start[:10].split("-")]
            years = str(max(0, date.today().year - y))
        except ValueError:
            years = ""

    return {
        "entity_type": entity_type,
        "abn_status": status,
        "abn_start_date": start[:10] if start else "",
        "gst_registered": "Y" if gst else "N",
        "years_trading": years,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="businesses CSV from search_businesses.py")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--sleep", type=float, default=0.4)
    args = parser.parse_args()
    load_env()
    guid = env_required("ABN_GUID")

    with Path(args.input).open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if args.limit:
        rows = rows[: args.limit]

    for i, row in enumerate(rows, start=1):
        name = (row.get("name") or "").strip()
        if not name:
            continue
        print(f"[{i}/{len(rows)}] ABN: {name}")
        try:
            info = abr_search_by_name(name, guid)
            if info.get("abn"):
                row.update(info)
                row["notes"] = ((row.get("notes") or "") + f" | ABN matched {today()}").strip(" |")
                print(f"  → {info.get('abn')} ({info.get('entity_type') or 'n/a'})")
            else:
                row["notes"] = ((row.get("notes") or "") + f" | ABN no match {today()}").strip(" |")
                print("  → no match")
        except Exception as exc:  # noqa: BLE001
            row["notes"] = ((row.get("notes") or "") + f" | ABN error: {exc}").strip(" |")
            print(f"  → ERROR: {exc}")
        time.sleep(args.sleep)

    out = OUTPUT / f"businesses_abn_{today()}.csv"
    for r in rows:
        for field in BUSINESS_FIELDS:
            r.setdefault(field, "")
    write_csv(out, rows, BUSINESS_FIELDS)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
