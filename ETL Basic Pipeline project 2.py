import pandas as pd 
from bs4 import BeautifulSoup
import requests
import numpy as np 
import sqlite3
from datetime import datetime

url='https://en.wikipedia.org/wiki/List_of_largest_banks'
table_attribs=['Name','MC_USD_Billion']
csv_path='./Largest_banks_data.csv'
db_name='Banks.db'
table_name='Largest_banks'
log_file='code_log.txt'

def log_progress(message):
    timestamp_format ='%Y-%h-%d-%H:%M:%S' 
    now=datetime.now() 
    timestamp=now.strftime(timestamp_format) 
    with open('code_log.txt','a') as f:
        f.write(timestamp + ' : ' + message + '\n')

def extract(url, table_attribs):
    html_page=requests.get(url).text
    soup=BeautifulSoup(html_page,'html.parser')
    df=pd.DataFrame(columns=table_attribs)
    tbody=soup.find_all('tbody')
    rows=tbody[0].find_all('tr')
    for row in rows:
        col=row.find_all('td')
        if len(col)!=0:
            dict_data={
                'Name':[col[1].text.replace('\n','')],
                'MC_USD_Billion':[float(col[2].text.replace(',', '').strip())]
            }
            df=pd.concat([df,pd.DataFrame(dict_data)],ignore_index=True)
    return df

def transform(df, csv_path):
    df2=pd.read_csv(csv_path)
    exchange_rate=df2.set_index('Currency').to_dict()['Rate']
    df['MC_GBP_Billion'] = [np.round(x*exchange_rate['GBP'],2) for x in df['MC_USD_Billion']]
    df['MC_EUR_Billion'] = [np.round(x*exchange_rate['EUR'],2) for x in df['MC_USD_Billion']]
    df['MC_INR_Billion'] = [np.round(x*exchange_rate['INR'],2) for x in df['MC_USD_Billion']]
    return df

def load_to_csv(df, output_path):
    df.to_csv(output_path)

def load_to_db(df, sql_connection, table_name):
 df.to_sql(table_name,sql_connection,if_exists='replace',index=False)

def run_query(query_statement, sql_connection):
    query_output=pd.read_sql(query_statement,sql_connection)
    print(query_output)


log_progress("Data extraction complete. Initiating Transformation process")
df=extract(url,table_attribs)

log_progress("Data transformation complete. Initiating Loading process")
df=transform(df,'exchange_rate.csv')       
print(df)

log_progress("Data saved to CSV file")
load_to_csv(df,csv_path)


log_progress("SQL Connection initiated")
sql_connection=sqlite3.connect(db_name)

log_progress("Data loaded to Database as a table, Executing queries")
load_to_db(df,sql_connection,table_name)

print("1st Query's output:")
run_query('SELECT * FROM Largest_banks',sql_connection)
print("2nd Query's output:")
run_query('SELECT AVG(MC_GBP_Billion) FROM Largest_banks',sql_connection)
print("3rd Query's output:")
run_query('SELECT Name from Largest_banks LIMIT 5',sql_connection)
log_progress("Process Complete")

log_progress("Server Connection closed")
sql_connection.close()
