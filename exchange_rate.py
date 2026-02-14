# import requests
import pandas as pd
import sqlite3
import time

conn = sqlite3.connect('臺銀.db')

#生成時間
date = pd.date_range('20260105', '20260120')
for d in date:
  d = d.strftime('%Y-%m-%d')
  sql = 'Select * from 匯率 where 日期="'+ d +'"'
  try:
    dfcheck = pd.read_sql(sql, conn)
  except:
    dfcheck = pd.DataFrame()

  if len(dfcheck) > 0:
    print(d, ':資料已存在', sep='')
    continue
  else:
    print(d, ':抓取資料', sep='')
  
  # 抓取資料
  url = 'https://rate.bot.com.tw/xrt/all/'+ d
  time.sleep(5)

  # resp = requests.get(url)
  # with open('匯率.html', 'w', encoding='utf-8') as fobj:
  #   fobj.write(resp.text) 

  list1 = pd.read_html(url)
  df = list1[0].iloc[:, :5]

  # 有抓到資料才繼續
  if len(df) > 1:
    df.columns = ['幣別', '現金買入', '現金賣出', '即期買入', '即期賣出']

    # 分出幣別代號
    df['幣別代號'] = df['幣別'].str.split(' ').str[1].str.replace('(', '').str.replace(')', '')
    df['幣別'] = df['幣別'].str.split(' ').str[0]
    df = df.set_index('幣別代號')

    # 存入資料庫
    df['日期'] = d
    df.to_sql('匯率', conn, if_exists='append')

    # 匯率轉為數字方便計算，coerce：無法轉換則顯示NaN
    for i in df.columns[1:5]:
      df[i] = pd.to_numeric(df[i], errors='coerce')

print('程式結束')