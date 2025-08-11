import pytest


from config import TEST_FILE_PATH
from analyzer import ExcelHandler

@pytest.fixture
def handler() -> ExcelHandler:
    handler = ExcelHandler()
    handler.from_file(file_path=TEST_FILE_PATH)
    return handler

def test_not_specified_file_load():
    """Tests for exception if file path is not specified"""
    handler = ExcelHandler()
    with pytest.raises(TypeError):
        handler.from_file()

def test_invalid_path_load():
    """Tests for ValueError if path is specified but is invalid"""
    handler = ExcelHandler()
    with pytest.raises(ValueError):
        handler.from_file("invalid/path/to/file")
        
def test_null_cleaning():
    """Tests for exception while cleaning data, when data is not specified"""
    handler = ExcelHandler()
    with pytest.raises(TypeError):
        handler.clean_data()