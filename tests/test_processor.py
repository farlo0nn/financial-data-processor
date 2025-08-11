import pytest
import pandas as pd
from analyzer import DataProcessor

@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "date": pd.to_datetime([
            "2025-01-05", "2025-01-10",
            "2025-02-01", "2025-02-15",
            "2025-02-20"
        ]),
        "amount": [100, -50, 200, -100, -25],
        "account_id": ["A", "A", "B", "B", "A"]
    })

def test_get_df_returns_internal_df(sample_df):
    """Test getting dataFrame with no arguments"""
    dp = DataProcessor(df=sample_df)
    result = dp._get_df()
    pd.testing.assert_frame_equal(result, sample_df)

def test_get_df_raises_if_none():
    """Test _get_df behaviour if no dataFrame is specified"""
    dp = DataProcessor()
    with pytest.raises(TypeError):
        dp._get_df(None)

def test_calculate_monthly_summary(sample_df):
    """Test calculating monthly summary for two different month"""
    dp = DataProcessor(df=sample_df)
    summary = dp.calculate_monthly_summary()

    assert len(summary) == 2

    jan = next(item for item in summary if str(item["month"]) == "2025-01")
    feb = next(item for item in summary if str(item["month"]) == "2025-02")

    assert jan["total_income"] == 100
    assert jan["total_expense"] == -50
    assert jan["net_balance"] == 50
    assert jan["transaction_count"] == 2
    assert jan["avg_transaction"] == 25  

    assert feb["total_income"] == 200
    assert feb["total_expense"] == -125
    assert feb["net_balance"] == 75
    assert feb["transaction_count"] == 3
    assert feb["avg_transaction"] == 25  # 75 / 3


def test_calculate_account_summary(sample_df):
    """Test calculating account summary for two different accounts"""
    dp = DataProcessor(df=sample_df)
    summary = dp.calculate_account_summary(None)

    account_a = next(acc for acc in summary if acc["account"] == "A")
    assert account_a["income"] == 100
    assert account_a["expense"] == -75
    assert account_a["balance"] == 25
    assert account_a["count"] == 3

    account_b = next(acc for acc in summary if acc["account"] == "B")
    assert account_b["income"] == 200
    assert account_b["expense"] == -100
    assert account_b["balance"] == 100
    assert account_b["count"] == 2
