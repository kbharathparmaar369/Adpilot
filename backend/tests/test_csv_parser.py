from datetime import date

import pytest

from app.services.csv_parser import CsvFormatError, parse_csv

HEADER = "campaign_name,platform,report_date,spend,impressions,clicks,conversions,revenue\n"


def make_csv(*rows: str) -> bytes:
    return (HEADER + "\n".join(rows)).encode()


def test_valid_row_is_parsed_and_platform_is_normalised():
    result = parse_csv(make_csv("Summer Sale,google,2025-01-05,1000,50000,2000,40,8000"))
    assert result.errors == []
    assert result.valid_rows[0].platform == "Google Ads"
    assert result.valid_rows[0].clicks == 2000


def test_missing_required_column_rejects_whole_file():
    with pytest.raises(CsvFormatError) as error:
        parse_csv(b"campaign_name,platform\nA,Google\n")
    assert "spend" in str(error.value)


def test_negative_spend_and_bad_date_are_reported_with_row_number():
    result = parse_csv(make_csv("A,Google,2025-13-45,-5,1000,10,1,50"))
    assert result.valid_rows == []
    assert result.errors[0].row_number == 2
    assert "spend is negative" in result.errors[0].message
    assert "not a valid date" in result.errors[0].message


def test_duplicate_row_in_same_file_is_flagged():
    row = "A,Google,2025-01-05,100,1000,10,1,50"
    result = parse_csv(make_csv(row, row))
    assert len(result.valid_rows) == 1
    assert result.errors[0].row_number == 3
    assert "duplicate" in result.errors[0].message.lower()


def test_clicks_greater_than_impressions_is_rejected():
    result = parse_csv(make_csv("A,Google,2025-01-05,100,10,50,1,50"))
    assert "clicks cannot be greater than impressions" in result.errors[0].message


def test_aggregate_file_with_start_date_is_accepted():
    csv_text = (
        "Campaign,Channel,Start Date,End Date,Budget Spent,Impressions,Clicks,Conversions,Revenue\n"
        "Diwali Push,Instagram,01-11-2025,30-11-2025,\"1,200.50\",90000,3000,60,12000\n"
    )
    result = parse_csv(csv_text.encode())
    assert result.errors == []
    row = result.valid_rows[0]
    assert row.report_date == date(2025, 11, 1)
    assert row.spend == 1200.50
