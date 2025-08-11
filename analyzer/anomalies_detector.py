import pandas as pd 


from logger import logger 
from typing import Literal, List, Dict, Any
from config import LARGE_TRANSACTION_THRESHOLD, \
                   WEEKEND_TRANSACTION_THRESHOLD, \
                   VELOCITY_TIME_WINDOW_MINUTES, \
                   VULNERABLE_ROUND_NUMBER_THRESHOLD


class Detector:

    def __init__(self, df: pd.DataFrame|None = None) -> None:
        self.df = df 
        self.anomalies = pd.DataFrame(columns = ['transaction_id', 'account_id', 'anomaly_category', 'severity'])

    def _get_df(self, df: pd.DataFrame|None) -> pd.DataFrame:
        """
        Get the active DataFrame, raising an error if none is set.

        Raises:
            TypeError: If both `self.df` and the provided `df` are None.
        """
        _df = self.df if df is None else df 
        
        if _df is None: 
            raise TypeError("Workbook was not set")
        
        return _df

    def detect_all_anomalies(self, df: pd.DataFrame|None = None) -> pd.DataFrame:
        """Searches for anomalies in processed Excel file"""
        logger.info("Collecting Anomalies")

        self._detect_large_transactions(df)
        self._detect_weekend_transactions(df)
        self._detect_round_numbers(df)
        self._detect_velocity_transactions(df)

        return self.anomalies

    def _add_anomaly(
            self, 
            transaction_id: str, 
            account_id: str, 
            anomaly_category: str = "General", 
            severity: Literal["LOW", "MIDDLE", "HIGH", "VERY HIGH"] = "MIDDLE"
        ) -> None:
        """Standardized anomaly adding"""
        self.anomalies = pd.concat(
            [
                pd.DataFrame([[
                    transaction_id, 
                    account_id, 
                    anomaly_category, 
                    severity]], 
                columns=self.anomalies.columns), 
                self.anomalies
            ], 
            ignore_index=True)

    def _detect_large_transactions(self, df: pd.DataFrame|None = None) -> None: 
        
        _df = self._get_df(df)
        if _df.empty: return 
        

        logger.info(f"transaction threshold is {LARGE_TRANSACTION_THRESHOLD}")
        large_transactions = _df[_df["amount"].abs() > LARGE_TRANSACTION_THRESHOLD]
        
        for _, row in large_transactions.iterrows():
            logger.info(f"Anomaly found in transaction: {row["transaction_id"]}")
            self._add_anomaly(
                transaction_id=row["transaction_id"],
                account_id=row["account_id"],
                anomaly_category="Large transaction", 
                severity="HIGH"
            ) 
        
    def _detect_round_numbers(self, df: pd.DataFrame|None = None) -> None: 
        _df = self._get_df(df)

        if _df.empty: return 
        
        round_number_transaction = _df[
            (_df["amount"].abs() % 100 == 0) & 
            (_df["amount"].abs() > VULNERABLE_ROUND_NUMBER_THRESHOLD)
        ] 
        
        for _, row in round_number_transaction.iterrows():
            logger.info(f"Anomaly found in transaction: {row['transaction_id']}")
            self._add_anomaly(
                transaction_id=row["transaction_id"],
                account_id=row["account_id"],
                anomaly_category="Round number in transaction", 
                severity="MIDDLE"
            ) 
 
    def _detect_velocity_transactions(self, df: pd.DataFrame|None = None) -> None: 
        """Detect high transaction velocity"""
        
        _df = self._get_df(df)
        
        if _df.empty: return 
        
        _df['datetime'] = pd.to_datetime(_df['date'].astype(str) + ' ' + _df['time'].astype(str))
        _df = _df.sort_values('datetime')
        
        time_delta = pd.Timedelta(seconds=VELOCITY_TIME_WINDOW_MINUTES)

        for account in _df['account_id'].unique():
            account_transactions = _df[_df['account_id'] == account].copy()
            for i in range(len(account_transactions) - 1): 
                
                if (account_transactions.iloc[i+1]['datetime'] - account_transactions.iloc[i]['datetime']) < time_delta:
                    self._add_anomaly(
                        account_transactions['transaction_id'][i],
                        account,
                        "Velocity Transaction",
                        "HIGH"
                    ) 
        
        logger.debug("Velocity transaction detection completed")

    def _detect_weekend_transactions(self, df: pd.DataFrame|None = None) -> None: 
        _df = self._get_df(df)
        
        if _df.empty: return 

        logger.info(_df["date"].dt.weekday)
        weekend_transactions = _df[
            (_df["date"].dt.weekday.isin([5,6])) & 
            (_df["amount"] > WEEKEND_TRANSACTION_THRESHOLD)
        ]

        for _, row in weekend_transactions.iterrows():
            logger.info(f"Anomaly found in transaction: {row["transaction_id"]}")
            self._add_anomaly(
                transaction_id=row["transaction_id"],
                account_id=row["account_id"],
                anomaly_category="Transaction on weekend", 
                severity="MIDDLE"
            )  
