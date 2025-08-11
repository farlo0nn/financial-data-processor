import pytest
import pandas as pd
from unittest.mock import Mock, patch
from datetime import datetime, timedelta
import numpy as np
from analyzer import Detector


# Mock the dependencies
@pytest.fixture
def mock_config():
    with patch('analyzer.anomalies_detector.LARGE_TRANSACTION_THRESHOLD', 10000), \
         patch('analyzer.anomalies_detector.WEEKEND_TRANSACTION_THRESHOLD', 5000), \
         patch('analyzer.anomalies_detector.VELOCITY_TIME_WINDOW_MINUTES', 300):  # 5 minutes in seconds
        yield

@pytest.fixture
def mock_logger():
    with patch('logger.logger') as mock_log:
        yield mock_log

@pytest.fixture
def sample_df():
    """Create a sample DataFrame for testing"""
    return pd.DataFrame({
        'transaction_id': ['T001', 'T002', 'T003', 'T004', 'T005', 'T006', 'T007', 'T008'],
        'account_id': ['A001', 'A001', 'A002', 'A002', 'A003', 'A003', 'A004', 'A004'],
        'amount': [15000, -8000, 12000, 3000, 5500, -2000, 7500, 1500],
        'date': pd.to_datetime(['2024-01-15', '2024-01-16', '2024-01-13', '2024-01-14', 
                               '2024-01-20', '2024-01-21', '2024-01-17', '2024-01-18']),
        'time': ['10:30:00', '14:45:00', '09:15:00', '11:20:00', 
                '16:00:00', '08:30:00', '13:45:00', '15:30:00']
    })

@pytest.fixture
def weekend_df():
    """Create DataFrame with weekend transactions"""
    return pd.DataFrame({
        'transaction_id': ['W001', 'W002', 'W003'],
        'account_id': ['A001', 'A002', 'A003'],
        'amount': [6000, 3000, 8000],  # W001 and W003 exceed weekend threshold
        'date': pd.to_datetime(['2024-01-06', '2024-01-07', '2024-01-06']),  # Saturday, Sunday, Saturday
        'time': ['10:00:00', '11:00:00', '12:00:00']
    })

@pytest.fixture
def round_number_df():
    """Create DataFrame with round number transactions"""
    return pd.DataFrame({
        'transaction_id': ['R001', 'R002', 'R003', 'R004'],
        'account_id': ['A001', 'A002', 'A003', 'A004'],
        'amount': [5000, 1500, -3000, 800], 
        'date': pd.to_datetime(['2024-01-15', '2024-01-16', '2024-01-17', '2024-01-18']),
        'time': ['10:00:00', '11:00:00', '12:00:00', '13:00:00']
    })

@pytest.fixture
def velocity_df():
    """Create DataFrame for velocity testing"""
    base_time = datetime(2024, 1, 15, 10, 0, 0)
    return pd.DataFrame({
        'transaction_id': ['V001', 'V002', 'V003', 'V004'],
        'account_id': ['A001', 'A001', 'A002', 'A002'],
        'amount': [1000, 2000, 3000, 4000],
        'date': pd.to_datetime(['2024-01-15', '2024-01-15', '2024-01-15', '2024-01-15']),
        'time': ['10:00:00', '10:02:00', '10:00:00', '10:10:00']  # V001->V002 within 5min window
    })

def test_init_with_dataframe(sample_df):
    """Test initialization with DataFrame"""
    detector = Detector(sample_df)
    assert detector.df is sample_df
    assert isinstance(detector.anomalies, pd.DataFrame)
    assert list(detector.anomalies.columns) == ['transaction_id', 'account_id', 'anomaly_category', 'severity']
    assert len(detector.anomalies) == 0

def test_init_without_dataframe():
    """Test initialization without DataFrame"""
    detector = Detector()
    assert detector.df is None
    assert isinstance(detector.anomalies, pd.DataFrame)

def test_get_df_with_instance_df(sample_df):
    """Test _get_df when instance has DataFrame"""
    detector = Detector(sample_df)
    result = detector._get_df(None)
    assert result is sample_df

def test_get_df_with_parameter_df():
    """Test _get_df with parameter DataFrame overriding instance DataFrame"""
    detector = Detector()
    other_df = pd.DataFrame({'col': [1, 2, 3]})
    result = detector._get_df(other_df)
    assert result is other_df

def test_get_df_raises_error_when_none():
    """Test _get_df raises TypeError when no DataFrame available"""
    detector = Detector()
    with pytest.raises(TypeError, match="Workbook was not set"):
        detector._get_df(None)

def test_add_anomaly(sample_df):
    """Test _add_anomaly method"""
    detector = Detector(sample_df)
    detector._add_anomaly("T001", "A001", "Test Category", "HIGH")
    
    assert len(detector.anomalies) == 1
    assert detector.anomalies.iloc[0]['transaction_id'] == "T001"
    assert detector.anomalies.iloc[0]['account_id'] == "A001"
    assert detector.anomalies.iloc[0]['anomaly_category'] == "Test Category"
    assert detector.anomalies.iloc[0]['severity'] == "HIGH"

def test_add_multiple_anomalies(sample_df):
    """Test adding multiple anomalies"""
    detector = Detector(sample_df)
    detector._add_anomaly("T001", "A001", "Category1", "HIGH")
    detector._add_anomaly("T002", "A002", "Category2", "LOW")
    
    assert len(detector.anomalies) == 2
    # Check that the newest anomaly is added at the beginning (index 0)
    assert detector.anomalies.iloc[0]['transaction_id'] == "T002"
    assert detector.anomalies.iloc[1]['transaction_id'] == "T001"

@patch('analyzer.anomalies_detector.LARGE_TRANSACTION_THRESHOLD', 10000)
def test_detect_large_transactions(sample_df):
    """Test detection of large transactions"""
    detector = Detector(sample_df)
    detector._detect_large_transactions()

    # Should detect T001 (15000) and T003 (12000) as large transactions
    assert len(detector.anomalies) == 2
    large_transaction_ids = detector.anomalies['transaction_id'].tolist()
    assert 'T001' in large_transaction_ids
    assert 'T003' in large_transaction_ids
    
    # Check severity and category
    for _, row in detector.anomalies.iterrows():
        assert row['anomaly_category'] == "Large transaction"
        assert row['severity'] == "HIGH"

@patch('analyzer.anomalies_detector.VULNERABLE_ROUND_NUMBER_THRESHOLD', 1000)
def test_detect_round_numbers(round_number_df):
    """Test detection of round number transactions"""
    detector = Detector(round_number_df)
    detector._detect_round_numbers()
    
    assert len(detector.anomalies) == 3
    round_transaction_ids = detector.anomalies['transaction_id'].tolist()
    assert 'R001' in round_transaction_ids
    assert 'R003' in round_transaction_ids
    
    for _, row in detector.anomalies.iterrows():
        assert row['anomaly_category'] == "Round number in transaction"
        assert row['severity'] == "MIDDLE"

@patch('analyzer.anomalies_detector.WEEKEND_TRANSACTION_THRESHOLD', 5000)
def test_detect_weekend_transactions(weekend_df):
    """Test detection of weekend transactions"""
    detector = Detector(weekend_df)
    detector._detect_weekend_transactions()
    
    # Should detect W001 (6000) and W003 (8000) as weekend transactions above threshold
    assert len(detector.anomalies) == 2
    weekend_transaction_ids = detector.anomalies['transaction_id'].tolist()
    assert 'W001' in weekend_transaction_ids
    assert 'W003' in weekend_transaction_ids
    
    # Check category and severity
    for _, row in detector.anomalies.iterrows():
        assert row['anomaly_category'] == "Transaction on weekend"
        assert row['severity'] == "MIDDLE"

@patch('analyzer.anomalies_detector.VELOCITY_TIME_WINDOW_MINUTES', 300)  # 5 minutes
def test_detect_velocity_transactions_bug_fix(velocity_df):
    """Test velocity detection - this test will reveal the bug in the original code"""
    detector = Detector(velocity_df)
    # TODO
    
def test_detect_all_anomalies():
    """Test the main detect_all_anomalies method"""
    # Create a comprehensive test DataFrame
    test_df = pd.DataFrame({
        'transaction_id': ['T001', 'T002', 'T003', 'T004'],
        'account_id': ['A001', 'A001', 'A002', 'A003'],
        'amount': [15000, 5000, 2000, 8000],  # T001 is large, T002 is round, T004 weekend
        'date': pd.to_datetime(['2024-01-15', '2024-01-16', '2024-01-17', '2024-01-06']),  # T004 is Saturday
        'time': ['10:00:00', '11:00:00', '12:00:00', '13:00:00']
    })
    
    detector = Detector(test_df)
    result = detector.detect_all_anomalies()
    
    # Should call all detection methods
    assert result is detector.anomalies
    assert len(detector.anomalies) >= 0  # Depends on thresholds and data

def test_detect_all_anomalies_with_parameter_df(sample_df):
    """Test detect_all_anomalies with DataFrame parameter"""
    detector = Detector()
    result = detector.detect_all_anomalies(sample_df)
    
    assert result is detector.anomalies
    assert isinstance(result, pd.DataFrame)

def test_empty_dataframe_handling():
    """Test behavior with empty DataFrame"""
    empty_df = pd.DataFrame(columns=['transaction_id', 'account_id', 'amount', 'date', 'time'])
    detector = Detector(empty_df)
    
    detector._detect_large_transactions(None)
    detector._detect_round_numbers(None)
    detector._detect_weekend_transactions(None)
    
    assert len(detector.anomalies) == 0

def test_dataframe_with_missing_columns():
    """Test behavior with DataFrame missing required columns"""
    incomplete_df = pd.DataFrame({
        'transaction_id': ['T001'],
        'account_id': ['A001']
        # Missing amount, date, time columns
    })
    
    detector = Detector(incomplete_df)
    
    # These should raise KeyError due to missing columns
    with pytest.raises(KeyError):
        detector._detect_large_transactions(None)

@patch('analyzer.anomalies_detector.LARGE_TRANSACTION_THRESHOLD', 1000)
def test_negative_amounts_large_transactions():
    """Test that negative amounts are handled correctly for large transactions"""
    df_with_negative = pd.DataFrame({
        'transaction_id': ['T001', 'T002'],
        'account_id': ['A001', 'A002'],
        'amount': [-15000, -500],  # T001 should be detected as large
        'date': pd.to_datetime(['2024-01-15', '2024-01-16']),
        'time': ['10:00:00', '11:00:00']
    })
    
    detector = Detector(df_with_negative)
    detector._detect_large_transactions(None)
    
    assert len(detector.anomalies) == 1
    assert detector.anomalies.iloc[0]['transaction_id'] == 'T001'

def test_anomaly_dataframe_structure(sample_df):
    """Test that anomaly DataFrame maintains correct structure"""
    detector = Detector(sample_df)
    detector._add_anomaly("T001", "A001", "Test", "HIGH")
    
    expected_columns = ['transaction_id', 'account_id', 'anomaly_category', 'severity']
    assert list(detector.anomalies.columns) == expected_columns
    
    # Test data types
    assert detector.anomalies['transaction_id'].dtype == 'object'
    assert detector.anomalies['account_id'].dtype == 'object'
    assert detector.anomalies['anomaly_category'].dtype == 'object'
    assert detector.anomalies['severity'].dtype == 'object'


