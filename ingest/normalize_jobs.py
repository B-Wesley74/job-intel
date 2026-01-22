import json
import os
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

SOURCE_NAME = "adzuna"

def iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()

def safe_int(x: Any) -> Optional[int]:
    try:
        if x is None:
            return None
        return int(float(x))
    except Exception:
        return None

def parse_job(job: Dict[str, Any]) -> Dict[str, Any]:
    # Adzuna job id is string-ish; keep it as string
    source_id = str(job.get("id", "")).strip()

    company = None
    if isinstance(job.get("company"), dict):
        company = job["company"].get("display_name")

    location = None
    if isinstance(job.get("location"), dict):
        location = job["location"].get("display_name")

    category = None
    if isinstance(job.get("category"), dict):
        category = job["category"].get("label")

    contract_type = job.get("contract_type") or None

    salary_min = safe_int(job.get("salary_min"))
    salary_max = safe_int(job.get("salary_max"))

    posted_at = job.get("created") or None

    # "adref" is not a stable ID; do NOT use it for dedupe
    url = job.get("redirect_url") or job.get("adref") or None

    # Keep lat/lon if present (useful for mapping later)
    latitude = job.get("latitude")
    longitude = job.get("longitude")

    return {
        "source": SOURCE_NAME,
        "source_id": source_id,
        "title": (job.get("title") or "").strip() or None,
        "company": (company or "").strip() or None,
        "location": (location or "").strip() or None,
        "category": (category or "").strip() or None,
        "contract_type": contract_type,
        "salary_min": salary_min,
        "salary_max": salary_max,
        "salary_is_predicted": str(job.get("salary_is_predicted") or "").strip() or None,
        "description": job.get("description") or "",
        "url": url,
        "posted_at": posted_at,
        "latitude": latitude,
        "longitude": longitude,
        "fetched_at": iso_now(),
    }

def dedupe(jobs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    seen = set()
    out = []
    for j in jobs:
        key = (j.get("source"), j.get("source_id"))
        if key in seen:
            continue
        seen.add(key)
        out.append(j)
    return out

def main():
    in_path = os.path.join("data", "jobs_raw.json")
    out_path = os.path.join("data", "jobs_normalized.json")

    if not os.path.exists(in_path):
        raise FileNotFoundError(f"Missing {in_path}. Run smoke_test.py first.")

    with open(in_path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    results = raw.get("results", [])
    normalized = [parse_job(j) for j in results]
    normalized = dedupe(normalized)

    os.makedirs("data", exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(normalized, f, ensure_ascii=False, indent=2)

    print(f"Normalized {len(normalized)} jobs -> {out_path}")
    if normalized:
        print("Example:", normalized[0])

if __name__ == "__main__":
    main()
