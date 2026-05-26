from __future__ import annotations

import csv
from datetime import datetime, timezone
from io import BytesIO, StringIO
from typing import Iterable

from openpyxl import Workbook

from app.utils.csv_utils import sanitize_cell


FULL_COLUMNS = [
    "company_name",
    "niche_pack",
    "niche",
    "city",
    "country",
    "website_url",
    "domain",
    "core_offering",
    "email",
    "phone",
    "whatsapp",
    "instagram",
    "linkedin",
    "contact_page_url",
    "booking_page_url",
    "platform_signal",
    "chatbot_detected",
    "ai_detected",
    "whatsapp_detected",
    "email_detected",
    "phone_detected",
    "booking_detected",
    "contact_form_detected",
    "manual_workflow_signal",
    "conversion_issue",
    "ai_lead_score",
    "score_reason",
    "best_pitch_angle",
    "quality_status",
    "source_query",
    "source_url",
    "last_checked_at",
]

PRESET_COLUMNS = {
    "free_sample": [
        "company_name",
        "niche",
        "city",
        "website_url",
        "contact_page_url",
        "whatsapp",
        "email",
        "ai_lead_score",
        "conversion_issue",
        "best_pitch_angle",
    ],
    "starter": FULL_COLUMNS,
    "starter_pack": FULL_COLUMNS,
    "growth_pack": FULL_COLUMNS,
    "agency_sales": [
        "company_name",
        "niche",
        "city",
        "country",
        "website_url",
        "email",
        "phone",
        "whatsapp",
        "platform_signal",
        "conversion_issue",
        "ai_lead_score",
        "score_reason",
        "best_pitch_angle",
        "last_checked_at",
    ],
    "ai_automation": [
        "company_name",
        "niche",
        "city",
        "website_url",
        "whatsapp",
        "email",
        "chatbot_detected",
        "booking_detected",
        "contact_form_detected",
        "manual_workflow_signal",
        "conversion_issue",
        "ai_lead_score",
        "best_pitch_angle",
        "last_checked_at",
    ],
    "local_business": [
        "company_name",
        "niche",
        "city",
        "country",
        "phone",
        "whatsapp",
        "email",
        "website_url",
        "core_offering",
        "ai_lead_score",
        "quality_status",
    ],
    "startup_vendor": FULL_COLUMNS,
    "subscription": FULL_COLUMNS,
    "subscription_pack": FULL_COLUMNS,
    "custom_pack": FULL_COLUMNS,
}


def build_metadata(
    *,
    name: str,
    niche_pack: str | None,
    niche: str | None,
    city: str | None,
    country: str | None,
    lead_count: int,
    min_score: int,
    subscription_cta_url: str | None = None,
    custom_request_url: str | None = None,
) -> list[tuple[str, str]]:
    return [
        ("dataset_name", name),
        ("niche_pack", niche_pack or ""),
        ("niche", niche or ""),
        ("location", ", ".join(part for part in (city, country) if part)),
        ("lead_count", str(lead_count)),
        ("collection_date", datetime.now(timezone.utc).date().isoformat()),
        ("minimum_score_threshold", str(min_score)),
        ("quality_criteria", "Qualified public business leads with contact details, business signals, score, reason, and outreach angle."),
        ("usage_notes", "Verify data before outreach and comply with applicable laws, platform terms, and outreach regulations."),
        ("subscription_cta_url", subscription_cta_url or ""),
        ("custom_dataset_request_url", custom_request_url or ""),
        (
            "disclaimer",
            "This tool is designed for collecting and organizing public business information. Users are responsible for complying with applicable laws, platform terms, and outreach regulations. Data should be verified before use.",
        ),
    ]


def render_csv(leads: Iterable[dict], metadata: list[tuple[str, str]], preset: str | None = None) -> str:
    columns = PRESET_COLUMNS.get(preset or "", FULL_COLUMNS)
    buffer = StringIO()
    writer = csv.writer(buffer)
    for key, value in metadata:
        writer.writerow([f"# {sanitize_cell(key)}", sanitize_cell(value)])
    writer.writerow([])
    writer.writerow(columns)
    for lead in leads:
        writer.writerow([sanitize_cell(lead.get(column)) for column in columns])
    return buffer.getvalue()


def render_xlsx(leads: list[dict], metadata: list[tuple[str, str]], preset: str | None = None) -> bytes:
    columns = PRESET_COLUMNS.get(preset or "", FULL_COLUMNS)
    workbook = Workbook()
    readme = workbook.active
    readme.title = "README Upgrade Info"
    readme.append(["Field", "Value"])
    for key, value in metadata:
        readme.append([sanitize_cell(key), sanitize_cell(value)])
    readme.append([])
    readme.append(["Upgrade"])
    readme.append(["Need fresh leads every month? Subscribe for 500+ new AI-filtered leads monthly."])
    readme.append(["Need a custom niche? Request dental clinics, law firms, real estate agents, contractors, startups, or other B2B niches."])

    sheet = workbook.create_sheet("Leads")
    sheet.append(columns)
    for lead in leads:
        sheet.append([sanitize_cell(lead.get(column)) for column in columns])

    output = BytesIO()
    workbook.save(output)
    return output.getvalue()
