import pandas as pd 

import os 


from logger import logger

class ExcelHandler:
    def __init__(self, df: pd.DataFrame|None = None) -> None:
        self.df = df

    def from_file(self, file_path: str|None = None) -> pd.DataFrame:
        """Load excel file"""
        if file_path is None:
            raise TypeError("File path was not provided")
        elif not os.path.exists(file_path):
            raise ValueError(f"File path {file_path} does not exist")
        try:
            self.df = self.__load_excel_file(file_path)
        except Exception as e:
            raise e
        return self.df 

    def validate_data_structure(self, df: pd.DataFrame|None) -> bool:
        """Validate the column structure of a provided Excel document"""
        _df = self.df if df is None else df 

        if _df is None: 
            return False

        required_cols = ['transaction_id', 'account_id', 'date', 'time', 'amount', 'transaction_type', 'description', 'merchant', 'category']

        # find fields, not present in df columns 
        missing_cols = [col for col in required_cols if col not in _df.columns]
        logger.info(required_cols)
        logger.info(missing_cols)
        if len(missing_cols)!=0:
            logger.error("Failed to validate data structure of an Excel file")
            return False 
        else:
            logger.success("Structure of provided Excel document is valid for processing")
            return True 

    def clean_data(self, df: pd.DataFrame|None) -> pd.DataFrame:
        """Validate and clean loaded excel file"""

        _df = self.df if df is None else df 
        
        if _df is None: 
            raise TypeError("Workbook was not set")
        
        original_count = len(_df)
        _df.drop_duplicates(subset=['transaction_id'])
        if len(_df) < original_count:
            logger.warning(f"Removed {original_count - len(_df)} duplicated entries") 
        
        _df = _df.dropna(subset=['transaction_id', 'account_id', 'date', 'amount'])
        _df['description'] = _df['description'].fillna('Unknown')
        _df['merchant'] = _df['merchant'].fillna('Unknown')
        _df['category'] = _df['category'].fillna('Unknown')

        # Data type conversions
        _df['date'] = pd.to_datetime(_df['date'])
        _df['amount'] = pd.to_numeric(_df['amount'], errors='coerce')
        _df['transaction_type'] = _df['transaction_type'].str.lower()
        
        # Remove invalid data
        _df = _df.dropna(subset=['amount'])
        
        logger.success(f"Data cleaning completed. Final count: {len(_df)} transactions")
        return _df

    @staticmethod
    def __load_excel_file(file_path: str) -> pd.DataFrame:
        return pd.read_excel(io=file_path)