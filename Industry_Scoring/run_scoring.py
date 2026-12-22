
"""Run the Day 06 business scoring and lead evaluation workflow."""

import json
from pathlib import Path

import pandas as pd

from scoring import (
    score_business,
    get_lead_priority,
    get_lead_assessment
)

BASE_DIR = Path(__file__).resolve().parent
FIXTURE_FILE = BASE_DIR / "fixtures" / "businesses.json"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_FILE = OUTPUT_DIR / "scoring_results.csv"

MINIMUM_ACCEPTANCE_SCORE = 50


def main():
    # Load business records
    with open(FIXTURE_FILE, "r", encoding="utf-8") as file:
        businesses = json.load(file)

    results = []

    # Score and evaluate every business
    for record in businesses:
        result = score_business(record)

        result["lead_assessment"] = get_lead_assessment(
            result["score"]
        )

        result["lead_priority"] = get_lead_priority(
            result["score"]
        )

        results.append(result)

    # Individual business reports
    print("\n========== BUSINESS SCORING RESULTS ==========\n")

    for result in results:
        print(f"Business: {result['business_name']}")
        print(f"Industry: {result['industry']}")
        print(f"Product/Service: {result['product_service']}")
        print(f"Score: {result['score']} / 100")

        print(f"Lead Assessment: {result['lead_assessment']}")
        print(f"Lead Priority: {result['lead_priority']}")

        print("Component Reasons:")

        for component, detail in result["component_reasons"].items():
            print(
                f"{component} => {detail['reason']} "
                f"| Points: {detail['points']}"
            )

        print("---------------------------------------------")

    # Industry performance summary
    frame = pd.DataFrame(results)

    summary = (
        frame.groupby("industry")["score"]
        .agg(["count", "mean", "max", "min"])
        .round(1)
    )

    print("\n========== INDUSTRY PERFORMANCE SUMMARY ==========\n")
    print(summary.to_string())

    # Business lead evaluation summary
    total_businesses = len(results)

    accepted_leads = sum(
        1 for item in results
        if item["lead_assessment"] == "PASS"
    )

    below_target = total_businesses - accepted_leads

    acceptance_rate = (
        (accepted_leads / total_businesses) * 100
        if total_businesses > 0 else 0
    )

    print("\n========== BUSINESS LEAD EVALUATION SUMMARY ==========\n")

    print(f"Total Businesses Evaluated : {total_businesses}")
    print(f"Accepted Leads             : {accepted_leads}")
    print(f"Leads Below Target         : {below_target}")
    print(f"Lead Acceptance Rate       : {acceptance_rate:.2f}%")
    print(f"Minimum Acceptance Score   : {MINIMUM_ACCEPTANCE_SCORE}/100")

    # Lead priority breakdown
    priority_counts = {
        "High-Priority Lead": 0,
        "Priority Lead": 0,
        "Potential Lead": 0,
        "Low-Priority Prospect": 0,
        "Unmatched Business": 0
    }

    for item in results:
        priority_counts[item["lead_priority"]] += 1

    print("\n========== LEAD PRIORITY BREAKDOWN ==========\n")

    for priority, count in priority_counts.items():
        print(f"{priority:<28}: {count}")

    # Export results to CSV
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    export_frame = frame.drop(
        columns=["component_reasons"],
        errors="ignore"
    )

    export_frame.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8"
    )

    print("\n========== REPORT EXPORT COMPLETED ==========\n")
    print("Business scoring report saved successfully!")
    print(f"CSV file: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
