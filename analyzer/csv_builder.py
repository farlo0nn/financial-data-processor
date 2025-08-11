import pandas as pd 
import uuid
import os 


from config import OUTPUT_DIR
from logger import logger

class CSVBuilder:

    def __init__(self) -> None:
        pass

    @staticmethod
    def save_dataframe_as_csv(df: pd.DataFrame, name: str|None = None) -> bool:
        name = str(uuid.uuid4().hex) if name is None else name+".csv"
        file_path = OUTPUT_DIR + name 

        if not os.path.exists(OUTPUT_DIR):
            raise FileExistsError(f"Unable to store file {name}, directory {OUTPUT_DIR} doesn't exist")

        try:
            df.to_csv(file_path, index=False)  
            logger.success(f"CSV file {name} was saved successfully")
            return True 
        except:
            logger.error("Error occurred while saving CSV file")
            return False 