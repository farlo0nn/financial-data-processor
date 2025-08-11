import os 
from analyzer import *

def main() -> None:
    file_path = ""

    while True:
        file_path = input("Please provide path to your excel file\n>")
        if os.path.exists(file_path):
            break


    filename = os.path.basename(file_path)
    handler = ExcelHandler()
    processer = DataProcessor()
    detector = Detector()
    builder = CSVBuilder()

    df = handler.from_file(file_path)
    if not handler.validate_data_structure(df):
        return 
    df = handler.clean_data(df)
    monthly_data = processer.calculate_monthly_summary(df)
    anomalies = detector.detect_all_anomalies(df)
    
    builder.save_dataframe_as_csv(anomalies, name=f"anomalies-{filename}")

    print(anomalies)

if __name__ == "__main__":
    main()
