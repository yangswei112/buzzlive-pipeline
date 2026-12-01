from utils.buzzwh import *
from clients.google_sheets import GoogleSheetsConn

from datetime import datetime, timedelta
import pendulum
from airflow.decorators import dag, task

#1. define local timezone
local_tz = pendulum.timezone("Asia/Jakarta")

#2. set default arguments for all tasks in the DAG
default_args = {
    "owner": "data_engineer",
    "retries": 1,
    "retry_delay": timedelta(minutes=1)
}

#3. define the DAG container
@dag(
    dag_id="buzzwh_monthly_pipeline",
    default_args=default_args,
    description="A monthly pipeline to update the GMV in the database and Google Sheets.",
    # Runs monthly
    schedule="0 11 1 * *",
    # Set to 1 month BEFORE Nov
    start_date=datetime(2026, 11, 1, tzinfo=local_tz),
    catchup=False,
    tags=['buzzwh', 'monthly_pipeline']
)

#4. define the tasks in the DAG
def buzzwh_monthly_pipeline():

    # # update gmv in the database
    # @task()
    # def update_monthly():
    #     shopee_report_path = '/mnt/c/datasets/shopee seller center/update/'
    #     tiktok_report_path = '/mnt/c/datasets/tiktok seller center/update/'

    #     update_shopee_sales(shopee_report_path)
    #     update_tiktok_sales(tiktok_report_path)

    # update gmv in google sheets
    @task()
    def update_gmv_in_google_sheets(start_date: str, end_date: str, spreadsheet_name = 'data-to-dashboard', worksheet_name = 'to-update'):
        gs = GoogleSheetsConn()
        """
        Update GMV data in Google Sheets
        """
        # get data from database
        print("retrieving data from database...")
        dfdb = get_gold_silver_data(start_date=start_date, end_date=end_date)
        dfdb['Date'] = dfdb['Date'].astype(str)

        # get data from google sheets
        print("retrieving data from google sheets...")
        dfgs = gs.get_dataframe_from_sheet(spreadsheet_name, worksheet_name)

        # update gmv in google sheets using data from database
        print("updating gmv data in google sheets...")
        dfgs['Sales'] = dfgs.apply(lambda row: dfdb.loc[(dfdb['Brand'] == row['Brand']) & (dfdb['Platform'] == row['Platform']) & (dfdb['Date'] == row['Date']) & (dfdb['HourDuration'] == row['Duration (Hour)']) & (dfdb['Viewers'] == row['Viewers']), 'Sales'].values[0] if not dfdb.loc[(dfdb['Brand'] == row['Brand']) & (dfdb['Platform'] == row['Platform']) & (dfdb['Date'] == row['Date']) & (dfdb['HourDuration'] == row['Duration (Hour)']) & (dfdb['Viewers'] == row['Viewers'])].empty else None, axis=1)
        dfgs['Orders'] = dfgs.apply(lambda row: dfdb.loc[(dfdb['Brand'] == row['Brand']) & (dfdb['Platform'] == row['Platform']) & (dfdb['Date'] == row['Date']) & (dfdb['HourDuration'] == row['Duration (Hour)']) & (dfdb['Viewers'] == row['Viewers']), 'Orders'].values[0] if not dfdb.loc[(dfdb['Brand'] == row['Brand']) & (dfdb['Platform'] == row['Platform']) & (dfdb['Date'] == row['Date']) & (dfdb['HourDuration'] == row['Duration (Hour)']) & (dfdb['Viewers'] == row['Viewers'])].empty else None, axis=1)
        dfgs['ItemsSold'] = dfgs.apply(lambda row: dfdb.loc[(dfdb['Brand'] == row['Brand']) & (dfdb['Platform'] == row['Platform']) & (dfdb['Date'] == row['Date']) & (dfdb['HourDuration'] == row['Duration (Hour)']) & (dfdb['Viewers'] == row['Viewers']), 'ItemsSold'].values[0] if not dfdb.loc[(dfdb['Brand'] == row['Brand']) & (dfdb['Platform'] == row['Platform']) & (dfdb['Date'] == row['Date']) & (dfdb['HourDuration'] == row['Duration (Hour)']) & (dfdb['Viewers'] == row['Viewers'])].empty else None, axis=1)

        # load updated data to google sheets
        print("loading updated gmv data to google sheets...")
        gs.load_dataframe_to_sheet(dfgs, spreadsheet_name, worksheet_name)

        print(f"Successfully updated GMV data in Google Sheets: {spreadsheet_name} - {worksheet_name}")

    # load shopee raw data with updated gmv for komisi
    @task()
    def load_raw_komisi_shopee_all(start_date, end_date, monthyear, folder_path):
        """
        monthyear = 'aug-2026'
        """
        gs = GoogleSheetsConn()
        brands = ['Deltomed','Heavenly Yogurt',
              'Samyang','Herbana','Herbamojo']
        for brand in brands:
            FOLDER_ID_shopee = folder_path
            sheet_name_shopee = f"{brand}-gmv-shopee-{monthyear}"
            df_shopee = get_silver_data_shopee(start_date=start_date, end_date=end_date, brand_name=brand)
            gs.create_sheet_in_folder(title=sheet_name_shopee, folder_id=FOLDER_ID_shopee)
            gs.load_dataframe_to_sheet(df = df_shopee, spreadsheet_name=sheet_name_shopee)

    # load tiktok raw data with updated gmv for komisi
    @task()
    def load_raw_komisi_tiktok_all(start_date, end_date, monthyear, folder_path):
        """
        monthyear = 'aug-2026'
        """
        gs = GoogleSheetsConn()
        brands = ['Deltomed',
              'Medikon','Samyang','Herbana','Air Mancur','Simba Cereal','Biarfit']
        for brand in brands:
            FOLDER_ID_tiktok = folder_path
            sheet_name_tiktok = f"{brand}-gmv-tiktok-{monthyear}"
            df_tiktok = get_silver_data_tiktok(start_date=start_date, end_date=end_date, brand_name=brand)
            gs.create_sheet_in_folder(title=sheet_name_tiktok, folder_id=FOLDER_ID_tiktok)
            gs.load_dataframe_to_sheet(df = df_tiktok, spreadsheet_name=sheet_name_tiktok)

    # load monthly shopee seller data to google sheets
    @task()
    def load_shopee_seller_to_sheet(start_date_monthly, end_date_monthly):
        gs = GoogleSheetsConn()
        shopee_seller_df = get_shopee_seller_data(start_date=start_date_monthly, end_date=end_date_monthly)
        gs.load_dataframe_to_sheet(shopee_seller_df, 'monthlyreport_shopee', 'from_db_shopee')

    # backup database
    @task()
    def backup_db(month: str):
        backup_database(monthyear=month) 

#5. set the task dependencies
    start_date = "2026-11-01"
    end_date = "2026-11-30"
    start_date_monthly = "2026-11-01"
    end_date_monthly = "2026-11-30"
    monthyear = "nov-2026"
    folder_path_shopee = "1n3zbFC0biyrQWTBjbtrOlHPh9Cw4b8jF"
    folder_path_tiktok = "1rS78gVQRBjWc5oqbd3cRaLUq-7voSeAe"
    month = "Nov2026"

    update_gmv_in_google_sheets(start_date, end_date) >> load_raw_komisi_shopee_all(start_date, end_date, monthyear, folder_path_shopee) >> load_raw_komisi_tiktok_all(start_date, end_date, monthyear, folder_path_tiktok) >> load_shopee_seller_to_sheet(start_date_monthly, end_date_monthly) >> backup_db(month)

#6. instantiate the DAG
buzzwh_monthly_pipeline_dag = buzzwh_monthly_pipeline()