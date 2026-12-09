# standardize every columns
from utils.buzzwh_helper_func import *
import pandas as pd
import emoji
import os
import pyodbc
from google.cloud import bigquery
import gspread
from gspread_dataframe import set_with_dataframe
import urllib.parse


def shopee_validation(shopee_path: str):
    """
    to validate shopee livestream data before transforming
    """
    shopee_file_names = os.listdir(shopee_path)
    count_file = 0
    required_columns_eng = ['Data Period', 'User Id','No.','Livestream Name','Start Time',
                            'Duration:','Engaged Viewers','Comments','ATC','Avg. Viewing Duration',
                            'Viewers','Orders(Placed Order)','Orders(Confirmed Order)','Items Sold(Placed Order)',
                            'Items Sold(Confirmed Order)','Sales(Placed Order)','Sales(Confirmed Order)']
        
    required_columns_ind = ['Periode Data','User Id','No.','Nama Livestream','Start Time','Durasi:',
                            'Penonton Aktif','Komentar','Tambah ke Keranjang','Rata-rata durasi ditonton',
                            'Penonton','Pesanan(Pesanan Dibuat)','Pesanan(Pesanan Siap Dikirim)',
                            'Produk Terjual(Pesanan Dibuat)','Produk Terjual(Pesanan Siap Dikirim)',
                            'Penjualan(Pesanan Dibuat)','Penjualan(Pesanan Siap Dikirim)']
    for file in shopee_file_names:
        try:
            loaded_file = pd.read_excel(shopee_path+file)
        except Exception as e:
            raise ValueError(f"Error occurred while reading file '{file}': {e}")
        else:
            count_col = 0
            for col in loaded_file.columns:
                if col in required_columns_eng or col in required_columns_ind:
                    count_col += 1
                else:
                    raise ValueError(f"Column '{col}' in the file '{file}' is not in the required columns list. Please check the column names in the input data.")
            if count_col == len(required_columns_eng):
                count_file += 1
            else:
                raise ValueError(f"File '{file}' does not have the required columns. Please check the column names in the input data.")
    if count_file == len(shopee_file_names):
        return True
    else:
        return False

def tiktok_validation(tiktok_path: str):
    """
    to validate tiktok livestream data before transforming
    """
    tiktok_file_names = os.listdir(tiktok_path)
    count_file = 0
    required_columns_eng = ['Creator ID','Product Clicks','Product Impressions','Shares','Comments',
                            'LIVE likes','Average viewing duration (LIVE streams)','New followers (Creator video)',
                            'Viewers','Views','Orders Paid','Average Price (Rp)','Unique customers',
                            'LIVE-attributed items sold','LIVE GMV (Rp)','LIVE-attributed GMV (Rp)',
                            'Duration','Launched Time','Creator','Nickname', 'Products added','Different Products Sold',
                            'LIVE indirect GMV (Rp)','Orders created','LIVE items sold','LIVE indirect items sold',
                            'CTR','CTOR']
    
    required_columns_ind = ['ID Kreator','Klik Produk','Produk Dilihat','Live Dibagikan','Komentar',
                            'Suka pada LIVE','Durasi menonton rata-rata (Siaran LIVE)','Pengikut baru (Video kreator)',
                            'Penonton','Live Stream Dilihat','Pesanan Dibayar','Harga Rata-Rata (Rp)',
                            'Pembeli unik','Produk yang terjual melalui LIVE','GMV dari LIVE (Rp)',
                            'GMV LIVE (Rp)','Durasi','Waktu Live','Kreator','Nama panggilan', 'Produk yang ditambahkan',
                            'Produk Terjual','GMV tidak langsung dari LIVE (Rp)','Pemesanan',
                            'Produk yang terjual dari LIVE','Produk yang terjual dari LIVE secara tidak langsung',
                            'CTR','CTOR']
    for file in tiktok_file_names:
        try:
            loaded_file = pd.read_excel(tiktok_path+file, skiprows=2, sheet_name='Sheet1')
        except Exception as e:
                    raise ValueError(f"Error occurred while reading file '{file}': {e}")
        
        else:
            count_col = 0
            for col in loaded_file.columns:
                if col in required_columns_eng or col in required_columns_ind:
                    count_col += 1
                else:
                    raise ValueError(f"Column '{col}' in the file '{file}' is not in the required columns list. Please check the column names in the input data.")
            if count_col == len(required_columns_eng):
                count_file += 1
            else:
                raise ValueError(f"File '{file}' does not have the required columns. Please check the column names in the input data.")
    if count_file == len(tiktok_file_names):
        return True
    else:
        return False

def shopee_transform(trial):
    """
    converting and standardizing every column in shopee livestream
    """
    count_step = 0
    # STEP 1 - matching all the column names
    try:
        print('STEP 1 PROCESS STARTS')
        eng = 'Livestream Name'
        ind = 'Nama Livestream'
        if ind in trial.columns:
            shopee_rename_columns = {'Periode Data': 'DataPeriod',
                                     'User Id': 'UserId',
                                     'No.': 'No',
                                     'Nama Livestream': 'LivestreamName',
                                     'Start Time': 'StartTime',
                                     'Durasi:': 'Duration',
                                     'Penonton Aktif': 'EngagedViewers',
                                     'Komentar': 'Comments',
                                     'Tambah ke Keranjang': 'ATC',
                                     'Rata-rata durasi ditonton': 'AvgViewingDuration',
                                     'Penonton': 'Viewers',
                                     'Pesanan(Pesanan Dibuat)': 'Orders_PlacedOrder',
                                     'Pesanan(Pesanan Siap Dikirim)': 'Orders_ConfirmedOrder',
                                     'Produk Terjual(Pesanan Dibuat)': 'ItemsSold_PlacedOrder',
                                     'Produk Terjual(Pesanan Siap Dikirim)': 'ItemsSold_ConfirmedOrder',
                                     'Penjualan(Pesanan Dibuat)': 'Sales_PlacedOrder',
                                     'Penjualan(Pesanan Siap Dikirim)': 'Sales_ConfirmedOrder'}
            trial = trial.rename(columns=shopee_rename_columns)
        else:
            shopee_rename_columns = {'Data Period': 'DataPeriod',
                                     'User Id': 'UserId',
                                     'No.': 'No',
                                     'Livestream Name': 'LivestreamName',
                                     'Start Time': 'StartTime',
                                     'Duration:': 'Duration',
                                     'Engaged Viewers': 'EngagedViewers',
                                     'Comments': 'Comments',
                                     'ATC': 'ATC',
                                     'Avg. Viewing Duration': 'AvgViewingDuration',
                                     'Viewers': 'Viewers',
                                     'Orders(Placed Order)': 'Orders_PlacedOrder',
                                     'Orders(Confirmed Order)': 'Orders_ConfirmedOrder',
                                     'Items Sold(Placed Order)': 'ItemsSold_PlacedOrder',
                                     'Items Sold(Confirmed Order)': 'ItemsSold_ConfirmedOrder',
                                     'Sales(Placed Order)': 'Sales_PlacedOrder',
                                     'Sales(Confirmed Order)': 'Sales_ConfirmedOrder'}
            trial = trial.rename(columns=shopee_rename_columns)
        print('STEP 1 PROCESS DONE, CONTINUE TO STEP 2')
        count_step += 1
    except Exception as e:
        print('ERROR OCCURED DURING STEP 1 PROCESS. THE ERROR IS: ', e)

    # STEP 2 - Livestream Name column: create host_id column by extracting the code in the column (#XXXX)
    try:
        print('STEP 2 PROCESS STARTS')
        trial['LivestreamName'] = trial['LivestreamName'].apply(lambda x: x.replace(",", ""))
        trial['live_host_id'] = trial['LivestreamName'].apply(
            lambda x: x.split("#")[-1].strip(" ").upper() if '#' in x else
            emoji.replace_emoji(x, replace=' ').split(' ')[-1].strip())
        trial['live_host_id'] = trial['live_host_id'].apply(lambda x: x.replace("", "NULL") if x == '' else x)
        print('STEP 2 PROCESS DONE, CONTINUE TO STEP 3')
        count_step += 1
    except Exception as e:
        print('ERROR OCCURED DURING STEP 2 PROCESS. THE ERROR IS: ', e)

    # STEP 3 - Start Time column: create a new formatted and separated start date and start time
    try:
        print('STEP 3 PROCESS STARTS')
        trial['live_start'] = pd.to_datetime(trial['StartTime'], format="%d-%m-%Y %H:%M")
        trial['live_start_date'] = pd.to_datetime(trial['StartTime'], format="%d-%m-%Y %H:%M").apply(lambda x: x.date())
        trial['live_start_time'] = pd.to_datetime(trial['StartTime'], format="%d-%m-%Y %H:%M").apply(lambda x: round_to_nearest_hour(x).time())
        print('STEP 3 PROCESS DONE, CONTINUE TO STEP 4')
        count_step += 1
    except Exception as e:
        print('ERROR OCCURED DURING STEP 3 PROCESS. THE ERROR IS: ', e)

    # STEP 4 - Duration column: create a new formatted duration column
    try:
        print('STEP 4 PROCESS STARTS')
        trial['live_duration'] = trial['Duration'].apply(
            lambda x: convert_into_minutes_duration(pd.to_datetime(x, format="%H:%M:%S").time()))
        print('STEP 4 PROCESS DONE, CONTINUE TO STEP 5')
        count_step += 1
    except Exception as e:
        print('ERROR OCCURED DURING STEP 4 PROCESS. THE ERROR IS: ', e)

    # STEP 5 - Engaged Viewers, Comments, ATC, Viewers, Orders(Placed Order), Orders(Confirmed Order), Items Sold(Placed Order), Items Sold(Confirmed Order)
    try:
        print('STEP 5 PROCESS STARTS')
        trial['live_engaged_viewers'] = trial['EngagedViewers'].apply(lambda x: convert_floated_numbers(x))
        trial['live_comments'] = trial['Comments'].apply(lambda x: convert_floated_numbers(x))
        trial['live_atc'] = trial['ATC'].apply(lambda x: convert_floated_numbers(x))
        trial['live_viewers'] = trial['Viewers'].apply(lambda x: convert_floated_numbers(x))
        trial['live_placed_orders'] = trial['Orders_PlacedOrder'].apply(lambda x: convert_floated_numbers(x))
        trial['live_confirmed_orders'] = trial['Orders_ConfirmedOrder'].apply(lambda x: convert_floated_numbers(x))
        trial['live_placed_items_sold'] = trial['ItemsSold_PlacedOrder'].apply(lambda x: convert_floated_numbers(x))
        trial['live_confirmed_items_sold'] = trial['ItemsSold_ConfirmedOrder'].apply(
            lambda x: convert_floated_numbers(x))
        print('STEP 5 PROCESS DONE, CONTINUE TO STEP 6')
        count_step += 1
    except Exception as e:
        print('ERROR OCCURED DURING STEP 5 PROCESS. THE ERROR IS: ', e)

    # STEP 6 - Avg. Viewing Duration: create a new formatted duration column
    try:
        print('STEP 6 PROCESS STARTS')
        trial['live_avg_viewing_duration'] = trial['AvgViewingDuration'].apply(
            lambda x: convert_into_seconds_duration(pd.to_datetime(x, format="%H:%M:%S").time()))
        print('STEP 6 PROCESS DONE, CONTINUE TO STEP 7')
        count_step += 1
    except Exception as e:
        print('ERROR OCCURED DURING STEP 6 PROCESS. THE ERROR IS: ', e)

    # STEP 7 - Sales(Placed Order), Sales(Confirmed Order)
    try:
        print('STEP 7 PROCESS STARTS')
        trial["live_placed_sales"] = trial['Sales_PlacedOrder'].apply(lambda x: convert_sales(x))
        trial["live_confirmed_sales"] = trial['Sales_ConfirmedOrder'].apply(lambda x: convert_sales(x))
        print('STEP 7 PROCESS DONE, CONTINUE TO THE LAST STEP')
        count_step += 1
    except Exception as e:
        print('ERROR OCCURED DURING STEP 7 PROCESS. THE ERROR IS: ', e)

    # STEP 8 - Add new column 'Studio'
    try:
        print('STEP 8 PROCESS STARTS')
        trial["Studio"] = '-'
        print('STEP 8 PROCESS DONE, ALL STEPS DONE')
        count_step += 1
    except Exception as e:
        print('ERROR OCCURED DURING STEP 8 PROCESS. THE ERROR IS: ', e)

    print("Total steps completed successfully:", count_step,"/8")
    if count_step == 8:
        print("all steps have been completed successfully")
        return trial
    else:
        raise ValueError("Not all steps have been completed successfully. Please check the error messages above for more details.")
    
def tiktok_transform_vers1(trial):
    """
    converting and standardizing every column in tiktok livestream version I
    """
    # tiktok I
    # STEP 1 - matching all the column names
    count_step = 0
    try:
        print('STEP 1 PROCESS STARTS')
        eng = 'Nickname'
        ind = 'Nama panggilan'
        if eng in trial.columns:
            sgd = 'LIVE indirect GMV (S$)' 
            if sgd in trial.columns:
                drop_col_tiktok1 = ['Nickname', 'Products added',
                                    'Different Products Sold',
                                    'LIVE indirect GMV (S$)','Orders created',
                                    'LIVE items sold','LIVE indirect items sold'
                                    ]
                tiktok1_rename_columns = {'Creator ID': 'CreatorId',
                                        'Product Clicks': 'ProductClicks',
                                        'Product Impressions': 'ProductImpressions',
                                        'Shares': 'Shares',
                                        'Comments': 'Comments',
                                        'LIVE likes': 'Likes',
                                        'Average viewing duration (LIVE streams)': 'AvgViewDuration',
                                        'New followers (Creator video)': 'NewFollowers',
                                        'Viewers': 'Viewers',
                                        'Views': 'Views',
                                        'Orders Paid': 'OrdersPaidFor',
                                        'Average Price (S$)': 'live_avg_price',
                                        'Unique customers': 'Customers',
                                        'LIVE-attributed items sold': 'ItemsSold',
                                        'LIVE GMV (S$)': 'live_gross_revenue',
                                        'LIVE-attributed GMV (S$)': 'live_direct_gmv',
                                        'Duration': 'Duration',
                                        'Launched Time': 'StartTime',
                                        'Creator': 'LivestreamCreator'}
                trial = trial.drop(drop_col_tiktok1, axis=1)
                trial = trial.rename(columns=tiktok1_rename_columns)
            else:
                drop_col_tiktok1 = ['Nickname', 'Products added',
                                    'Different Products Sold',
                                    'LIVE indirect GMV (Rp)','Orders created',
                                    'LIVE items sold','LIVE indirect items sold'
                                    ]
                tiktok1_rename_columns = {'Creator ID': 'CreatorId',
                                        'Product Clicks': 'ProductClicks',
                                        'Product Impressions': 'ProductImpressions',
                                        'Shares': 'Shares',
                                        'Comments': 'Comments',
                                        'LIVE likes': 'Likes',
                                        'Average viewing duration (LIVE streams)': 'AvgViewDuration',
                                        'New followers (Creator video)': 'NewFollowers',
                                        'Viewers': 'Viewers',
                                        'Views': 'Views',
                                        'Orders Paid': 'OrdersPaidFor',
                                        'Average Price (Rp)': 'live_avg_price',
                                        'Unique customers': 'Customers',
                                        'LIVE-attributed items sold': 'ItemsSold',
                                        'LIVE GMV (Rp)': 'live_gross_revenue',
                                        'LIVE-attributed GMV (Rp)': 'live_direct_gmv',
                                        'Duration': 'Duration',
                                        'Launched Time': 'StartTime',
                                        'Creator': 'LivestreamCreator'}
                trial = trial.drop(drop_col_tiktok1, axis=1)
                trial = trial.rename(columns=tiktok1_rename_columns)
        else:
            drop_col_tiktok1 = ['Nama panggilan', 'Produk yang ditambahkan',
                                'Produk Terjual',
                                'GMV tidak langsung dari LIVE (Rp)','Pemesanan',
                                'Produk yang terjual dari LIVE','Produk yang terjual dari LIVE secara tidak langsung'
                                ]
            tiktok1_rename_columns = {'ID Kreator': 'CreatorId',
                                    'Klik Produk': 'ProductClicks',
                                    'Produk Dilihat': 'ProductImpressions',
                                    'Live Dibagikan': 'Shares',
                                    'Komentar': 'Comments',
                                    'Suka pada LIVE': 'Likes',
                                    'Durasi menonton rata-rata (Siaran LIVE)': 'AvgViewDuration',
                                    'Pengikut baru (Video kreator)': 'NewFollowers',
                                    'Penonton': 'Viewers',
                                    'Live Stream Dilihat': 'Views',
                                    'Pesanan Dibayar': 'OrdersPaidFor',
                                    'Harga Rata-Rata (Rp)': 'live_avg_price',
                                    'Pembeli unik': 'Customers',
                                    'Produk yang terjual melalui LIVE': 'ItemsSold',
                                    'GMV dari LIVE (Rp)': 'live_direct_gmv',
                                    'GMV LIVE (Rp)': 'live_gross_revenue',
                                    'Durasi': 'Duration',
                                    'Waktu Live': 'StartTime',
                                    'Kreator': 'LivestreamCreator'}
            trial = trial.drop(drop_col_tiktok1, axis=1)
            trial = trial.rename(columns=tiktok1_rename_columns)
        print('STEP 1 PROCESS DONE, CONTINUE TO NEXT STEP')
        count_step += 1
    except Exception as e:
        print('ERROR OCCURED DURING STEP 1 PROCESS. THE ERROR IS: ', e)

    # STEP 2 - Start time column
    try:
        print('STEP 2 PROCESS STARTS')
        trial['live_start_date'] = pd.to_datetime(trial['StartTime']).apply(lambda x: x.date())
        trial['live_start_time'] = pd.to_datetime(trial['StartTime']).apply(lambda x: round_to_nearest_hour(x).time())
        print('STEP 2 PROCESS DONE, CONTINUE TO NEXT STEP')
        count_step += 1
    except Exception as e:
        print('ERROR OCCURED DURING STEP 2 PROCESS. THE ERROR IS: ', e)

    # STEP 3 - duration
    try:
        print('STEP 3 PROCESS STARTS')
        trial['live_duration'] = trial['Duration'].apply(lambda x: convert_duration_tiktok(x))
        print('STEP 3 PROCESS DONE, CONTINUE TO NEXT STEP')
        count_step += 1
    except Exception as e:
        print('ERROR OCCURED DURING STEP 3 PROCESS. THE ERROR IS: ', e)

    # STEP 4 - CTOR & CTR
    try:
        print('STEP 4 PROCESS STARTS')
        trial['live_ctor'] = trial['CTOR'].apply(lambda x: float(x.strip("%")))
        trial['live_ctr'] = trial['CTR'].apply(lambda x: float(x.strip("%")))
        print('STEP 4 PROCESS DONE, CONTINUE TO NEXT STEP')
        count_step += 1
    except Exception as e:
        print('ERROR OCCURED DURING STEP 4 PROCESS. THE ERROR IS: ', e)

    # STEP 5 - Add new column 'Studio'
    try:
        print('STEP 5 PROCESS STARTS')
        trial["Studio"] = '-'
        print('STEP 5 PROCESS DONE, ALL STEPS DONE')
        count_step += 1
    except Exception as e:
        print('ERROR OCCURED DURING STEP 5 PROCESS. THE ERROR IS: ', e)

    # STEP 6 - re-arrange the column order
    try:
        print('STEP 6 PROCESS STARTS')
        tiktok_column_order = ['CreatorId', 'LivestreamCreator',
                                'StartTime', 
                                'Duration', 
                                'live_direct_gmv',
                                'OrdersPaidFor', 
                                'ItemsSold', 
                                'Customers', 
                                'live_avg_price', 
                                'CTOR',
                                'live_gross_revenue', 
                                'Viewers', 
                                'Views', 
                                'AvgViewDuration', 
                                'Comments',
                                'Shares', 
                                'Likes', 
                                'NewFollowers', 
                                'ProductImpressions',
                                'ProductClicks', 
                                'CTR', 
                                'live_start_date', 
                                'live_start_time',
                                'live_duration', 
                                'live_ctor', 
                                'live_ctr',
                                'Studio']
        trial = trial[tiktok_column_order]
        print('STEP 6 PROCESS DONE, ALL STEPS DONE')
        count_step += 1
    except Exception as e:
        print('ERROR OCCURED DURING STEP 6 PROCESS. THE ERROR IS: ', e)

    print("Total steps completed successfully:", count_step,"/6")
    if count_step == 6:
        print("all steps have been completed successfully")
        return trial
    else:
        raise ValueError("Not all steps have been completed successfully. Please check the error messages above for more details.")


def tiktok_transform_vers2(trial):
    """
    converting and standardizing every column in tiktok livestream version II
    """
    # tiktok II
    # STEP 1 - matching all the column names
    try:
        print('STEP 1 PROCESS STARTS')
        drop_col_tiktok2 = ['GMV/1K shows', 'GMV/1K views', 'Peak viewers']
        tiktok2_rename_columns = {'Creator Id': 'CreatorId',
                                  'Product clicks': 'ProductClicks',
                                  'Product impressions': 'ProductImpressions',
                                  'Avg. view duration': 'AvgViewDuration',
                                  'New followers': 'NewFollowers',
                                  'Orders paid for': 'OrdersPaidFor',
                                  'Avg. price': 'AvgPrice',
                                  'Items sold': 'ItemsSold',
                                  'Direct GMV': 'DirectGMV',
                                  'Gross revenue': 'GrossRevenue',
                                  'Start time': 'StartTime',
                                  'Livestream': 'LivestreamCreator',
                                  'CTOR (SKU orders)': 'CTOR'}
        trial = trial.drop(drop_col_tiktok2, axis=1)
        trial = trial.rename(columns=tiktok2_rename_columns)
        print('STEP 1 PROCESS DONE, CONTINUE TO NEXT STEP')
    except Exception as e:
        print('ERROR OCCURED DURING STEP 1 PROCESS. THE ERROR IS: ', e)

    # Livestream Creator: create host_id column by extracting the code
    #     trial['host_id'] = trial['LivestreamCreator'].apply(lambda x: x.split("#")[-1].upper())

    # STEP 2 - Start time column
    try:
        print('STEP 2 PROCESS STARTS')
        # same as tiktok I
        trial['live_start_date'] = pd.to_datetime(trial['StartTime']).apply(lambda x: x.date())
        trial['live_start_time'] = pd.to_datetime(trial['StartTime']).apply(lambda x: round_to_nearest_hour(x).time())
        print('STEP 2 PROCESS DONE, CONTINUE TO NEXT STEP')
    except Exception as e:
        print('ERROR OCCURED DURING STEP 2 PROCESS. THE ERROR IS: ', e)

    # STEP 3 - Duration column
    try:
        print('STEP 3 PROCESS STARTS')
        trial['live_duration'] = trial['Duration'].apply(lambda x: round(x / 60))
        print('STEP 3 PROCESS DONE, CONTINUE TO NEXT STEP')
    except Exception as e:
        print('ERROR OCCURED DURING STEP 3 PROCESS. THE ERROR IS: ', e)

    # STEP 4 - Direct GMV, Gross GMV, Avg. Price column
    try:
        print('STEP 4 PROCESS STARTS')
        trial['live_direct_gmv'] = trial['DirectGMV'].apply(lambda x: convert_sales(x))
        trial['live_gross_revenue'] = trial['GrossRevenue'].apply(lambda x: convert_sales(x))
        trial['live_avg_price'] = trial['AvgPrice'].apply(lambda x: convert_sales(x))
        print('STEP 4 PROCESS DONE, CONTINUE TO NEXT STEP')
    except Exception as e:
        print('ERROR OCCURED DURING STEP 4 PROCESS. THE ERROR IS: ', e)

    # STEP 5 - CTR & CTOR column
    try:
        print('STEP 5 PROCESS STARTS')
        trial['live_ctr'] = trial['CTR'].apply(lambda x: round(x * 100, 2))
        trial['live_ctor'] = trial['CTOR'].apply(lambda x: round(x * 100, 2))
        print('STEP 5 PROCESS DONE, CONTINUE TO NEXT STEP')
    except Exception as e:
        print('ERROR OCCURED DURING STEP 5 PROCESS. THE ERROR IS: ', e)

    # STEP 6 - Add new column 'Studio'
    try:
        print('STEP 6 PROCESS STARTS')
        trial["Studio"] = '-'
        print('STEP 6 PROCESS DONE, ALL STEPS DONE')
    except Exception as e:
        print('ERROR OCCURED DURING STEP 6 PROCESS. THE ERROR IS: ', e)

    return trial


def shopee_transform_action(shopee_path: str, result_path: str, min_date: str):
    """
    to transform and save shopee live data to csv
    """
    shopee_file_names = os.listdir(shopee_path)

    transformed_shopee_lst = []

    print('SHOPEE TRANSFORMING PROCESS STARTS')

    for file in shopee_file_names:
        loaded_file = pd.read_excel(shopee_path+file)
        print(file + " " + "is loaded")
        transformed_file = shopee_transform(loaded_file)
        print(file + " " + "is transformed")
        transformed_shopee_lst.append(transformed_file)
        print("############################################################")
        
    print('all the shopee files have been transformed')
    print('SHOPEE TRANSFORMING PROCESS DONE')

    ready_to_db_shopee_silver = pd.concat(transformed_shopee_lst)
    # ready_to_db_shopee_silver.to_csv(result_path+'ready_to_db_shopee_silver.csv', index=False)
    ready_to_db_shopee_silver[ready_to_db_shopee_silver['live_start_date'] >= datetime.strptime(min_date, '%Y-%m-%d').date()].to_csv(result_path+'ready_to_db_shopee_silver.csv', index=False, lineterminator="\r\n", encoding="utf-8")

    shopee_bronze_db = ['DataPeriod', 'UserId', 'No', 'LivestreamName', 'StartTime', 'Duration',
                        'EngagedViewers', 'Comments', 'ATC', 'AvgViewingDuration', 'Viewers',
                        'Orders_PlacedOrder', 'Orders_ConfirmedOrder', 'ItemsSold_PlacedOrder',
                        'ItemsSold_ConfirmedOrder', 'Sales_PlacedOrder', 'Sales_ConfirmedOrder',
                        'live_host_id', 'live_start', 'live_start_date','live_viewers']

    ready_to_db_shopee_bronze = ready_to_db_shopee_silver[shopee_bronze_db]
    # ready_to_db_shopee_silver[shopee_bronze_db].to_csv(result_path+'ready_to_db_shopee_bronze.csv', index=False)
    ready_to_db_shopee_silver[shopee_bronze_db][ready_to_db_shopee_silver['live_start_date'] >= datetime.strptime(min_date, '%Y-%m-%d').date()].to_csv(result_path+'ready_to_db_shopee_bronze.csv', index=False, lineterminator="\r\n", encoding="utf-8")

    print('all the shopee files are ready to be loaded to database')
    print('the shape of new shopee bronze data: ', ready_to_db_shopee_bronze.shape)
    print('the shape of new shopee silver data: ', ready_to_db_shopee_silver.shape)


def tiktok_transform_action(tiktok_path: str, result_path: str, min_date: str):
    """
    to transform and save tiktok live to csv
    """
    tiktok_file_names = os.listdir(tiktok_path)

    transformed_tiktok_lst = []

    print('TIKTOK 1 TRANSFORMING PROCESS STARTS')
    # TRANSFORM TIKTOK 1
    for file in tiktok_file_names:
        loaded_file = pd.read_excel(tiktok_path+file, skiprows=2, sheet_name='Sheet1')
        print(file + " " + "is loaded")
        transformed_file = tiktok_transform_vers1(loaded_file)
        print(file + " " + "is transformed")
        transformed_tiktok_lst.append(transformed_file)
        print("############################################################")
    print('TIKTOK 1 TRANSFORMING PROCESS DONE')  

    print('all the tiktok files have been transformed')

    ready_to_db_tiktok = pd.concat(transformed_tiktok_lst)
    # ready_to_db_tiktok.to_csv(result_path+'ready_to_db_tiktok.csv', index=False)
    ready_to_db_tiktok[ready_to_db_tiktok['live_start_date'] >= datetime.strptime(min_date, '%Y-%m-%d').date()].to_csv(result_path+'ready_to_db_tiktok.csv', index=False, lineterminator="\r\n", encoding="utf-8")

    print('all the tiktok files are ready to be loaded to database')
    print('the shape of new tiktok data: ', ready_to_db_tiktok.shape)


def update_shopee_sales(shopee_path: str, connection_db: str):
    """
    updating shopee live sales monthly on database
    """
    shopee_file_names = os.listdir(shopee_path)
    # declare PYODBC connection with the string
    conn = pyodbc.connect(connection_db)
    # declaring cursor
    cursor = conn.cursor()

    transformed_shopee_lst = []

    print('SHOPEE TRANSFORMING PROCESS STARTS')

    for file in shopee_file_names:
        loaded_file = pd.read_excel(shopee_path+file)
        print(file + " " + "is loaded")
        transformed_file = shopee_transform(loaded_file)
        print(file + " " + "is transformed")
        transformed_shopee_lst.append(transformed_file)
        print("############################################################")
        
    print('all the shopee files have been transformed')
    print('SHOPEE TRANSFORMING PROCESS DONE')

    ready_to_db_shopee_silver_update = pd.concat(transformed_shopee_lst)

    # Update Shopee Sales
    ready_to_update_shopee_silver = ready_to_db_shopee_silver_update[['UserId','live_start','live_placed_orders', 'live_confirmed_orders',
                                                                'live_placed_items_sold', 'live_confirmed_items_sold','live_placed_sales',
                                                                'live_confirmed_sales']]
    # ready_to_update_shopee_silver.head()

    for index, row in ready_to_update_shopee_silver.iterrows():
        query_update_sales_shopee = f"""
                        UPDATE silver.shopee_livestreaming
                        SET live_confirmed_sales = {row['live_confirmed_sales']},
                            live_placed_sales = {row['live_placed_sales']},
                            live_confirmed_items_sold = {row['live_confirmed_items_sold']},
                            live_placed_items_sold = {row['live_placed_items_sold']},
                            live_confirmed_orders = {row['live_confirmed_orders']},
                            live_placed_orders = {row['live_placed_orders']}
                        WHERE UserId = {row['UserId']}
                        AND live_start = '{row['live_start']}'
                    """
        # update
        cursor.execute(query_update_sales_shopee)
        conn.commit()
        
    cursor.close()

    print("ALL THE SHOPEE SALES DATA HAVE BEEN UPDATED ON DATABASE")


def update_tiktok_sales(tiktok_path: str, connection_db: str):
    """
    updating tiktok live sales monthly on database
    """
    tiktok_file_names = os.listdir(tiktok_path)
    # declare PYODBC connection with the string
    conn = pyodbc.connect(connection_db)
    # declaring cursor
    cursor = conn.cursor()

    # TRANSFORM TIKTOK LIVESTREAMING
    transformed_tiktok_lst = []

    print('TIKTOK 1 TRANSFORMING PROCESS STARTS')
    # TRANSFORM TIKTOK 1
    for file in tiktok_file_names:
        loaded_file = pd.read_excel(tiktok_path+file, skiprows=2, sheet_name='Sheet1')
        print(file + " " + "is loaded")
        transformed_file = tiktok_transform_vers1(loaded_file)
        print(file + " " + "is transformed")
        transformed_tiktok_lst.append(transformed_file)
        print("############################################################")
    print('TIKTOK 1 TRANSFORMING PROCESS DONE')  
    
    print('all the tiktok files have been transformed')

    ready_to_db_tiktok_update = pd.concat(transformed_tiktok_lst)  
    
    # Update Tiktok Sales
    ready_to_update_tiktok = ready_to_db_tiktok_update[['CreatorId','StartTime','live_direct_gmv','OrdersPaidFor','ItemsSold','Customers']]
    # ready_to_update_tiktok.head()

    for index, row in ready_to_update_tiktok.iterrows():
        query_update_sales_tiktok = f"""
                        UPDATE silver.tiktok_livestreaming
                        SET live_direct_gmv = {row['live_direct_gmv']},
                            OrdersPaidFor = {row['OrdersPaidFor']},
                            ItemsSold = {row['ItemsSold']},
                            Customers = {row['Customers']}
                        WHERE CreatorId = {row['CreatorId']}
                        AND StartTime = '{row['StartTime']}'
                    """
        # update
        cursor.execute(query_update_sales_tiktok)
        conn.commit()
        
    cursor.close()

    print("ALL THE TIKTOK SALES DATA HAVE BEEN UPDATED ON DATABASE")


# def load_to_db(connection_string: str, start_date: str, end_date: str):
#     """
#     to load shopee & tiktok data to database
#     """
#     conn = pyodbc.connect(connection_string)
#     cursor = conn.cursor()
#     query = f"""
#             EXEC bronze.load_info;
#             EXEC bronze.load_tiktok;
#             EXEC bronze.load_shopee;
#             EXEC silver.load_info;
#             EXEC silver.load_tiktok;
#             EXEC silver.load_shopee;
#             EXEC silver.filter_brand_tiktok @start_date='{start_date}', @end_date='{end_date}';
#             EXEC silver.filter_brand_shopee @start_date='{start_date}', @end_date='{end_date}';
#         """
#     cursor.execute(query)
#     conn.commit()
#     cursor.close()

#     print('data has been loaded to database')


# def get_raw_data_from_db(connection_string: str, start_date: str, end_date: str) -> pd.DataFrame:
#     """
#     to get raw data from database
#     """
#     conn = pyodbc.connect(connection_string)
#     query_raw_shopee = f"""
#             SELECT * FROM gold.ShopeeRawDataForHR
#             WHERE live_start_date BETWEEN '{start_date}' AND '{end_date}';
#     """

#     query_raw_tiktok = f"""
#             SELECT * FROM gold.TiktokRawDataForHR
#             WHERE live_start_date BETWEEN '{start_date}' AND '{end_date}';
#     """

#     df_raw_shopee = pd.read_sql_query(query_raw_shopee, conn)
#     df_raw_tiktok = pd.read_sql_query(query_raw_tiktok, conn)
#     df_raw_tiktok.rename(columns={'LivestreamCreator':'LivestreamName'}, inplace=True)
#     df_raw = pd.concat([df_raw_shopee,df_raw_tiktok])
    
#     conn.close()

#     print('raw data has been retrieved from database')

#     return df_raw

# def load_to_bigquery(df: pd.DataFrame, table_id: str):
#     """
#     to load dataframe to bigquery
#     """
#     client = bigquery.Client()
#     job = client.load_table_from_dataframe(df, table_id)
#     job.result()  # Wait for the job to complete.
#     print(f"Loaded {job.output_rows} rows into {table_id}.")

# def get_gold_silver_data(connection_string: str, start_date: str, end_date: str) -> pd.DataFrame:
#     """
#     to get gold silver data from database
#     """
#     conn = pyodbc.connect(connection_string)
#     query_gold_silver_shopee = f"""
#             SELECT * FROM gold.WeeklyShopeeLive
#             WHERE Date BETWEEN '{start_date}' AND '{end_date}'
#             AND Studio = 'Klaten'
#             ORDER BY Brand, Date, StartLive ASC;
#     """
#     query_gold_silver_tiktok = f"""
#             SELECT * FROM gold.WeeklyTiktokLive
#             WHERE Date BETWEEN '{start_date}' AND '{end_date}'
#             AND Studio = 'Klaten'
#             ORDER BY Brand, Date, StartLive ASC;
#     """

#     df_gold_silver_shopee = pd.read_sql_query(query_gold_silver_shopee, conn)
#     df_gold_silver_tiktok = pd.read_sql_query(query_gold_silver_tiktok, conn)
#     df_merged_gold_silver = pd.concat([df_gold_silver_shopee, df_gold_silver_tiktok])
    
#     conn.close()

#     print('gold silver data has been retrieved from database')

#     return df_merged_gold_silver

# def load_to_google_sheets(df: pd.DataFrame, spreadsheet_name: str, worksheet_name: str):
#     """
#     to load dataframe to google sheets
#     """
#     gc = gspread.service_account(filename="C:\\Users\\ASUS\\Documents\\Data Engineering\\BuzzliveWarehouse\\gcp-keys\\hashent-410002-1f512c3626a9.json")
#     spreadsheet = gc.open(spreadsheet_name)
#     worksheet = spreadsheet.worksheet(worksheet_name)
#     worksheet.clear()  # Clear existing content in the worksheet
#     set_with_dataframe(worksheet, df, row=1, col=1)  # Write the DataFrame to the worksheet
#     print("DataFrame has been loaded to Google Sheets.")

# def get_silver_data_shopee(connection_string: str, start_date: str, end_date: str, brand_name: str) -> pd.DataFrame:
#     """
#     to get silver shopee data from database
#     """
#     conn = pyodbc.connect(connection_string)
#     query_silver_shopee = f"""
#             SELECT * FROM silver.shopee_livestreaming
#             WHERE live_start_date BETWEEN '{start_date}' AND '{end_date}'
#             AND UserId = (SELECT brand_id FROM silver.brand_info WHERE brand_name='{brand_name}' AND platform='Shopee')
#             AND Studio = 'Klaten'
#             ORDER BY StartTime;
#     """

#     df_silver_shopee = pd.read_sql_query(query_silver_shopee, conn)
    
#     conn.close()

#     print('silver shopee data has been retrieved from database')

#     return df_silver_shopee

# def get_silver_data_tiktok(connection_string: str, start_date: str, end_date: str, brand_name: str) -> pd.DataFrame:
#     """
#     to get silver tiktok data from database
#     """
#     conn = pyodbc.connect(connection_string)
#     query_silver_tiktok = f"""
#             SELECT * FROM silver.tiktok_livestreaming
#             WHERE live_start_date BETWEEN '{start_date}' AND '{end_date}'
#             AND CreatorId = (SELECT brand_id FROM silver.brand_info WHERE brand_name='{brand_name}' AND platform='Tiktok')
#             AND Studio = 'Klaten'
#             ORDER BY StartTime;
#     """

#     df_silver_tiktok = pd.read_sql_query(query_silver_tiktok, conn)
    
#     conn.close()

#     print('silver tiktok data has been retrieved from database')

#     return df_silver_tiktok

# # Database backups
# def backup_database(connection_string: str, monthyear: str):
#     """
#     to backup database to a specified path
#     """
#     conn = pyodbc.connect(connection_string)
#     cursor = conn.cursor()
#     query_backup = f"""
#                 BACKUP DATABASE BuzzliveWarehouse
#                 TO DISK = 'C:\SQLBackups\BuzzliveWarehouse-{monthyear}.bak'
#                 WITH FORMAT,
#                 MEDIANAME = 'SQLServerBackups',
#                 NAME = 'Full Backup of BuzzliveWarehouse';
#                     """
#     cursor.execute(query_backup)
#     conn.commit()
#     cursor.close()
#     print('database has been backed up')

# def get_shopee_seller_data(connection_string: str, start_date: str, end_date: str) -> pd.DataFrame:
#     """
#     to get shopee seller data from database
#     """
#     conn = pyodbc.connect(connection_string)
#     query_shopee_seller = f"""
#             SELECT * FROM silver.shopee_livestreaming
#             LEFT JOIN silver.brand_info ON silver.shopee_livestreaming.UserId = silver.brand_info.brand_id
#             WHERE live_start_date BETWEEN '{start_date}' AND '{end_date}'
#             AND Studio = 'Klaten'
#             AND brand_category = 'Shopee SMS'
#             ORDER BY brand_name, live_start_date, live_start_time;
#     """

#     df_shopee_seller = pd.read_sql_query(query_shopee_seller, conn)
    
#     conn.close()

#     print('shopee seller data has been retrieved from database')

#     return df_shopee_seller

def get_prelive_data():
    """
    to get prelive data from google sheets
    """

    # 1. Replace with your actual Sheet ID and Tab Name
    sheet_id = "1dNI_Tzu3-Lm_StD0NF11wW2kIbEv9uurQ87VkGIHjP4"
    shopee_brands = ['beeme','herbamojo','herbana','samyang',
                    'heavenly','deltomed','irishlab','reniafriani',
                    'urbanx', '109pillow']
 
    tiktok_brands = ['beeme','herbana','samyang','airmancur','simba',
                    'deltomed','biarfit','rapa tech','qigerie','sandisk','indoteknik 77',
                      'paloma','buds organics','evaluna','kouo']

    mapping_ids_tiktok = {'beeme':'6807765550317208577',
                              'herbana':'7112304615630586906',
                              'samyang':'7433695592373289991',
                              'airmancur':'7065096069994513409',
                              'simba':'7088910145409123330',
                            'deltomed':'7155695311490941979',
                            'biarfit':'7067422620690514970',
                            'rapa tech':'7695438748833809416',
                              'qigerie':'7082269534070326298',
                              'sandisk':'7502321828334748690',
                              'indoteknik 77':'7698974881266746376',
                              'paloma':'7697185904121922578',
                              'buds organics':'7366114040525784069',
                              'evaluna':'7704205281600750644',
                              'kouo':'7079451954968118277'}
    df_tiktok = []
    df_shopee = []
    for brand in shopee_brands:
        shopee_sheet_name = urllib.parse.quote(f"{brand}_shopee")

        # 2. Construct the export URL
        shopee_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:csv&sheet={shopee_sheet_name}"

        # 3. Read into a Pandas DataFrame
        df_shopee.append(pd.read_csv(shopee_url))
    df_merged_shopee = pd.concat(df_shopee, ignore_index=True)

    for brand in tiktok_brands:
        tiktok_sheet_name = urllib.parse.quote(f"{brand}_tiktok")

        # 2. Construct the export URL
        tiktok_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:csv&sheet={tiktok_sheet_name}"

        # 3. Read into a Pandas DataFrame
        url_csv = pd.read_csv(tiktok_url)
        url_csv['ID'] = mapping_ids_tiktok[brand]
        df_tiktok.append(url_csv)
    df_merged_tiktok = pd.concat(df_tiktok, ignore_index=True)

    df_merged = pd.concat([df_merged_shopee, df_merged_tiktok], ignore_index=True)
    df_merged['Tanggal'] = pd.to_datetime(df_merged['Tanggal'])
    df_merged['Schedule Start'] = pd.to_datetime(df_merged['Schedule Start']).dt.strftime('%H:%M:%S')
    df_merged['Schedule End'] = pd.to_datetime(df_merged['Schedule End']).dt.strftime('%H:%M:%S')
    df_merged = df_merged.rename(columns={'Schedule Start': 'ScheduleStart', 'Schedule End': 'ScheduleEnd'})

    mapping = {'00:00:00':'23:59:00'}

    df_merged['ScheduleStart'] = df_merged['ScheduleStart'].replace(mapping)
    df_merged['ScheduleEnd'] = df_merged['ScheduleEnd'].replace(mapping)
    df_merged['Merchant'] = df_merged['Merchant'].str.title()
    df_merged['Platform'] = df_merged['Platform'].str.title()

    df_merged['ID'] = df_merged['ID'].fillna(0)
    df_merged['ID'] = df_merged['ID'].astype('int')
    df_merged['ID'] = df_merged['ID'].astype('str')

    print("All brands' prelive data has been extracted.")

    return df_merged

def find_host(df_prelive, id, date, start_time, end_time, platform):
    """
    to find the host of the livestreaming based on brand, date, start_time, end_time, and platform
    """
    result = df_prelive.query(f"ID == '{id}' and Platform == '{platform}' and Tanggal == '{date}' and ScheduleStart >= '{start_time}' and ScheduleEnd <= '{end_time}'")
    final = ", ".join(sorted(result.Host.values.tolist()))
    return final