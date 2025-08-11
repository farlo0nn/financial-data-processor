import pandas as pd 


from typing import Dict, Any, List
from logger import logger

class DataProcessor:
    def __init__(self, df: pd.DataFrame|None = None) -> None:
        self.df = df 

    def _get_df(self, df: pd.DataFrame|None = None) -> pd.DataFrame:
        """
        Get the active DataFrame, raising an error if none is set.

        Raises:
            TypeError: If both `self.df` and the provided `df` are None.
        """
        _df = self.df if df is None else df 
        
        if _df is None: 
            raise TypeError("Workbook was not set")
        
        return _df

    def calculate_monthly_summary(self, df: pd.DataFrame|None = None) -> List[Dict[str, Any]]: 
        _df = self._get_df(df)

        _df["month"] = _df["date"].dt.to_period('M')
        months_data = []

        for month, group in _df.groupby("month"):
            income = group[group["amount"] > 0]["amount"].sum()
            expense = group[group["amount"] < 0]["amount"].sum()
            net_balance = income + expense
            count = len(group)
            avg_transaction = net_balance / float(count) if count > 0 else 0 

            
            months_data.append({
                "month": month,
                "total_income": round(income, 2),
                "total_expense": round(expense, 2),
                "net_balance": round(net_balance, 2),
                "transaction_count": count,
                "avg_transaction": avg_transaction
            })

            logger.info(f"Month {month}: {count} transactions, net: {round(net_balance,2)}")
        
        logger.success(f"Successfully processed data for {len(months_data)}")
        return months_data

    def calculate_account_summary(self, df: pd.DataFrame|None) -> List[Dict[str, Any]]: 
        _df = self._get_df(df)

        accounts_data = []

        for account_id, group in _df.groupby("account_id"):
            income = group[group["amount"] > 0]["amount"].sum()
            expense = group[group["amount"] < 0]["amount"].sum()
            balance = income + expense
            count = len(group)

            accounts_data.append({
                "account": account_id, 
                "income": income, 
                "expense": expense,
                "balance": balance,
                "count": count 
            })

        return accounts_data