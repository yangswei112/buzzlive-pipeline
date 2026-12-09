from utils.buzzwh_transform import *
from utils.buzzwh import *
from clients.bigquery import BigQueryConn
from clients.google_sheets import GoogleSheetsConn

from datetime import datetime, timedelta
import pendulum
from airflow.decorators import dag, task

#1. define local timezone
local_tz = pendulum.timezone("Asia/Jakarta")

#2. set defaulT arguments for all tasks in the DAG
default_args = {
    "owner": "data_engineer",
    "retries": 1,
    "retry_delay": timedelta(minutes=1),
}

#3. defite the DAG container
@dag(
    dag_id="buzzwh_weekly_pipeline",
    default_args=default_args,
    description="A weekly pipeline to extract, transform, and load data from Shopee and Tiktok seller center to the database, BigQuery, and Google Sheets",
    # Runs every Monday at 11:00 AM (0th minute, 11th hour, day of week 1 = Monday)
    schedule="0 11 * * 1",
    # Set to 1 week BEFORE Nov 23 so the first interval finishes on Nov 23 at 11:00 AM
    start_date=datetime(2026, 11, 16, tzinfo=local_tz),
    catchup=False, # # Prevents backfilling past dates when unpaused
    tags=["buzzwh", "weekly_pipeline"],
)
def buzzwh_weekly_pipeline():

    # EXTRACT
    @task()
    def extract():
        """
        to extract data from source (shopee & tiktok seller center)
        """
        shopee_report_path = '/mnt/c/datasets/shopee seller center/to-trf/'
        tiktok_report_path = '/mnt/c/datasets/tiktok seller center/to-trf/'

        return shopee_report_path, tiktok_report_path

    # TRANSFORM
    @task()
    def transform(extracted_paths, mindate):
        """
        to transform extracted data to match the database schema
        """
        result_path = '/mnt/c/datasets/result/'
        extracted_shopee_path, extracted_tiktok_path = extracted_paths
        if shopee_validation(extracted_shopee_path):
            shopee_transform_action(extracted_shopee_path, result_path, min_date=mindate)
        else:
            raise ValueError("Shopee data validation failed. Please check the extracted data.")
        if tiktok_validation(extracted_tiktok_path):
            tiktok_transform_action(extracted_tiktok_path, result_path, min_date=mindate)
        else:
            raise ValueError("TikTok data validation failed. Please check the extracted data.")

    # LOAD
    @task()
    def load_to_database(start_date_weekly, end_date_weekly):
        """
        to load the transformed data to the database
        """
        # load the transformed data to database
        load_to_db(start_date=start_date_weekly, end_date=end_date_weekly)

        print("data successfully loaded into database")

    @task()
    def load_to_bigquery(start_date_weekly, end_date_weekly):
        bq = BigQueryConn()
        # load the gold bronze data to bigquery
        gold_bronze_df = get_raw_data_from_db(start_date=start_date_weekly, end_date=end_date_weekly)
        # gold_bronze_df['live_start_date'] = gold_bronze_df['live_start_date'].astype("string")
        bq.load_dataframe_to_bigquery(gold_bronze_df)

        print("data successfully loaded to bigquery")

    @task()
    def load_to_gsheet(start_date_weekly, end_date_weekly):
        gs = GoogleSheetsConn()
        # get the data from db
        gold_silver_df = get_gold_silver_data(start_date=start_date_weekly, end_date=end_date_weekly)
        # transform
        gold_silver_df['StartLive'] = gold_silver_df['StartLive'].apply(lambda x: x.strftime('%H:%M:%S'))
        gold_silver_df['EndLive'] = gold_silver_df['EndLive'].apply(lambda x: x.strftime('%H:%M:%S'))
        mapping = {'00:00:00':'23:59:00'}
        gold_silver_df['StartLive'] = gold_silver_df['StartLive'].replace(mapping)
        gold_silver_df['EndLive'] = gold_silver_df['EndLive'].replace(mapping)
        # find host
        print("Mapping host from prelive data")
        # getting the prelive data
        df_prelive = get_prelive_data()
        gold_silver_df['Host'] = gold_silver_df.apply(lambda row: find_host(df_prelive=df_prelive, id=row['ID'], date=row['Date'], start_time=row['StartLive'], end_time=row['EndLive'], platform=row['Platform']), axis=1)
        
        # load the gold silver data to google sheet
        gs.load_dataframe_to_sheet(gold_silver_df, spreadsheet_name='data-to-dashboard', worksheet_name='from_db')

        # return gold_silver_df
        print("data successfully loaded to 'data-to-dashboard' google sheet")

    @task()
    def load_silver_to_sheets(start_date_weekly, end_date_weekly):
        brand_gsheet_dct = {
        'Beeme': "BEEME REPORT 2026 (NEW)",
        'Deltomed': 'DELTOMED REPORT 2026',
        'Heavenly Yogurt': 'HEAVENLY YOGURT REPORT 2026 (NEW)',
        'Biarfit': 'MEDIKON REPORT 2026 (NEW)',
        'Samyang': 'SAMYANG FOOD INDONESIA REPORT 2026 (NEW)',
        'Herbana': 'HERBANA REPORT 2026 (NEW)',
        'Herbamojo': 'HERBAMOJO REPORT 2026 (NEW)',
        'Air Mancur': 'AIR MANCUR REPORT 2026 (NEW)',
        'Simba Cereal': 'SIMBA CEREAL REPORT 2026 (NEW)'}
        gs = GoogleSheetsConn()
        for brand, gsheet in brand_gsheet_dct.items():
            silver_shopee_df = get_silver_data_shopee(start_date=start_date_weekly, end_date=end_date_weekly, brand_name=brand)
            silver_tiktok_df = get_silver_data_tiktok(start_date=start_date_weekly, end_date=end_date_weekly, brand_name=brand)
            gs.load_dataframe_to_sheet(df=silver_shopee_df, spreadsheet_name=gsheet, worksheet_name='from_db_shopee')
            gs.load_dataframe_to_sheet(df=silver_tiktok_df, spreadsheet_name=gsheet, worksheet_name='from_db_tiktok')
            print(f"{brand} data has been loaded to google sheets")

        print("data successfully loaded to each brand gsheets")

    #4. define the order of tasks in the DAG
    mindate = "2026-12-01"
    start_date_weekly = "2026-12-01"
    end_date_weekly = "2026-12-06"

    extracted_data = extract()
    transformed_data = transform(extracted_data, mindate)

    transformed_data >> load_to_database(start_date_weekly, end_date_weekly) >> [load_to_bigquery(start_date_weekly, end_date_weekly), load_to_gsheet(start_date_weekly, end_date_weekly) , load_silver_to_sheets(start_date_weekly, end_date_weekly)]

#5. instantiate the DAG
buzzwh_weekly_pipeline_dag = buzzwh_weekly_pipeline()

