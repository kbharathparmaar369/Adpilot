import io
import math
import re
from dataclasses import dataclass, field
from datetime import date, datetime

import pandas as pd

DATE_FORMATS = ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y")

# Internal column name -> accepted names in uploaded files (after normalising headers).
# The first alias found in the file wins.
COLUMN_ALIASES = {
    "campaign_name": ["campaign_name", "campaign", "name"],
    "platform": ["platform", "channel", "marketing_channel", "ad_platform"],
    "report_date": ["report_date", "date"],
    "start_date": ["start_date", "campaign_start_date"],
    "end_date": ["end_date", "campaign_end_date"],
    "status": ["status", "campaign_status"],
    "campaign_type": ["campaign_type", "type"],
    "spend": ["spend", "marketing_spend", "budget_spent", "budget_spent_inr", "cost", "amount_spent"],
    "impressions": ["impressions", "impression"],
    "clicks": ["clicks", "click"],
    "conversions": ["conversions", "conversion"],
    "revenue": ["revenue", "revenue_generated", "revenue_generated_inr", "total_revenue", "sales"],
}
REQUIRED_COLUMNS = [
    "campaign_name", "platform", "spend", "impressions", "clicks", "conversions", "revenue",
]
MONEY_COLUMNS = ("spend", "revenue")
COUNT_COLUMNS = ("impressions", "clicks", "conversions")

PLATFORM_NAMES = {
    "google": "Google Ads",
    "google ads": "Google Ads",
    "instagram": "Instagram",
    "instagram ads": "Instagram",
    "facebook": "Facebook",
    "facebook ads": "Facebook",
}


class CsvFormatError(Exception):
    """The whole file is unusable (wrong format, empty, missing columns)."""


@dataclass
class ParsedRow:
    campaign_name: str
    platform: str
    report_date: date
    start_date: date | None
    end_date: date | None
    status: str
    campaign_type: str | None
    spend: float
    impressions: int
    clicks: int
    conversions: int
    revenue: float


@dataclass
class RowError:
    row_number: int  # line number in the file; line 1 is the header
    message: str


@dataclass
class ParseResult:
    rows_in_file: int
    valid_rows: list[ParsedRow] = field(default_factory=list)
    errors: list[RowError] = field(default_factory=list)


def parse_csv(content: bytes) -> ParseResult:
    """Read and validate a CSV. Raises CsvFormatError if the file itself is unusable;
    otherwise returns the valid rows and a per-row list of problems."""
    table = _rename_columns(_read_csv(content))
    _check_required_columns(table)

    result = ParseResult(rows_in_file=len(table))
    first_row_of: dict[tuple, int] = {}

    for position, record in enumerate(table.to_dict("records")):
        row_number = position + 2
        parsed, problems = _parse_row(record)

        if parsed is not None:
            key = (parsed.campaign_name, parsed.platform, parsed.report_date)
            if key in first_row_of:
                problems.append(
                    f"Duplicate of row {first_row_of[key]} (same campaign, platform and date)"
                )
            else:
                first_row_of[key] = row_number

        if problems:
            result.errors.append(RowError(row_number, "; ".join(problems)))
        else:
            result.valid_rows.append(parsed)

    return result


def _read_csv(content: bytes) -> pd.DataFrame:
    # Read everything as text so we do our own validation and error messages.
    try:
        table = pd.read_csv(
            io.BytesIO(content), dtype=str, keep_default_na=False, encoding="utf-8-sig"
        )
    except UnicodeDecodeError:
        raise CsvFormatError("The file is not valid UTF-8 text. Save it as 'CSV UTF-8'.")
    except pd.errors.EmptyDataError:
        raise CsvFormatError("The file is empty.")
    except pd.errors.ParserError as error:
        raise CsvFormatError(f"The file could not be read as CSV: {error}")

    if table.empty:
        raise CsvFormatError("The file has a header row but no data rows.")
    return table


def _normalise_header(header: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", header.strip().lower()).strip("_")


def _rename_columns(table: pd.DataFrame) -> pd.DataFrame:
    table = table.rename(columns={col: _normalise_header(col) for col in table.columns})
    renames = {}
    for internal_name, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in table.columns:
                renames[alias] = internal_name
                break
    return table.rename(columns=renames)


def _check_required_columns(table: pd.DataFrame) -> None:
    missing = [name for name in REQUIRED_COLUMNS if name not in table.columns]
    if "report_date" not in table.columns and "start_date" not in table.columns:
        missing.append("report_date (or start_date)")
    if missing:
        raise CsvFormatError(
            f"Missing required columns: {', '.join(missing)}. "
            f"Columns found in your file: {', '.join(table.columns)}"
        )


def _parse_row(record: dict) -> tuple[ParsedRow | None, list[str]]:
    problems: list[str] = []

    name = _clean(record.get("campaign_name"))
    platform_raw = _clean(record.get("platform"))
    if not name:
        problems.append("campaign_name is missing")
    if not platform_raw:
        problems.append("platform is missing")

    numbers: dict[str, float] = {}
    for column in MONEY_COLUMNS + COUNT_COLUMNS:
        value, problem = _parse_number(record.get(column), column, column in COUNT_COLUMNS)
        if problem:
            problems.append(problem)
        else:
            numbers[column] = value

    report_date, problem = _parse_date(record.get("report_date"), "report_date")
    if problem:
        problems.append(problem)
    start_date, problem = _parse_date(record.get("start_date"), "start_date")
    if problem:
        problems.append(problem)
    end_date, problem = _parse_date(record.get("end_date"), "end_date")
    if problem:
        problems.append(problem)

    # Daily files have report_date. Aggregate files only have start_date.
    row_date = report_date or start_date
    if row_date is None and not problems_mention_date(problems):
        problems.append("report_date or start_date is missing")

    if "clicks" in numbers and "impressions" in numbers and numbers["clicks"] > numbers["impressions"]:
        problems.append("clicks cannot be greater than impressions")

    if problems:
        return None, problems

    parsed = ParsedRow(
        campaign_name=name,
        platform=PLATFORM_NAMES.get(platform_raw.lower(), platform_raw.title()),
        report_date=row_date,
        start_date=start_date,
        end_date=end_date,
        status=(_clean(record.get("status")) or "active").lower()[:30],
        campaign_type=_clean(record.get("campaign_type")) or None,
        spend=numbers["spend"],
        impressions=numbers["impressions"],
        clicks=numbers["clicks"],
        conversions=numbers["conversions"],
        revenue=numbers["revenue"],
    )
    return parsed, []


def problems_mention_date(problems: list[str]) -> bool:
    return any("date" in problem for problem in problems)


def _clean(value) -> str:
    return "" if value is None else str(value).strip()


def _parse_number(raw, column: str, whole_number: bool) -> tuple[float | None, str | None]:
    text = _clean(raw).replace(",", "").replace("₹", "").replace("$", "").strip()
    if text == "":
        return None, f"{column} is missing"
    try:
        number = float(text)
    except ValueError:
        return None, f"{column} '{_clean(raw)}' is not a number"
    if not math.isfinite(number):
        return None, f"{column} '{_clean(raw)}' is not a valid number"
    if number < 0:
        return None, f"{column} is negative"
    if whole_number:
        if not number.is_integer():
            return None, f"{column} must be a whole number"
        return int(number), None
    return round(number, 2), None


def _parse_date(raw, column: str) -> tuple[date | None, str | None]:
    text = _clean(raw)
    if text == "":
        return None, None  # blank is allowed here; the row check decides if a date is required
    for date_format in DATE_FORMATS:
        try:
            return datetime.strptime(text, date_format).date(), None
        except ValueError:
            continue
    return None, f"{column} '{text}' is not a valid date (use YYYY-MM-DD or DD-MM-YYYY)"
