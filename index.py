import pandas as pd
import sqlite3

availability = pd.read_excel('23.03.xlsx', sheet_name='наличие')
marks = pd.read_excel('23.03.xlsx', sheet_name='марки')
dealers = pd.read_excel('23.03.xlsx', sheet_name='дилеры')

availability.columns = ['id_oper', 'date', 'id_car', 'id_dealer', 'qty', 'type']
marks.columns = ['id_car', 'category', 'name']
dealers.columns = ['id_dealer', 'address', 'director']

conn = sqlite3.connect(':memory:')

availability.to_sql('availability', conn, index=False, if_exists='replace')
marks.to_sql('marks', conn, index=False, if_exists='replace')
dealers.to_sql('dealers', conn, index=False, if_exists='replace')

query = '''
SELECT 
    (SELECT COALESCE(SUM(qty), 0) FROM availability 
     WHERE date <= '2022-01-01' 
     AND id_dealer IN (SELECT id_dealer FROM dealers WHERE address LIKE '%Москва%')
     AND id_car IN (SELECT id_car FROM marks WHERE category = 'Отечественные автомобили')
     AND type = 'Поступило дилеру')
    -
    (SELECT COALESCE(SUM(qty), 0) FROM availability 
     WHERE date <= '2022-01-01' 
     AND id_dealer IN (SELECT id_dealer FROM dealers WHERE address LIKE '%Москва%')
     AND id_car IN (SELECT id_car FROM marks WHERE category = 'Отечественные автомобили')
     AND type = 'Отдано покупателю')
    -
    ((SELECT COALESCE(SUM(qty), 0) FROM availability 
     WHERE date <= '2021-01-01' 
     AND id_dealer IN (SELECT id_dealer FROM dealers WHERE address LIKE '%Москва%')
     AND id_car IN (SELECT id_car FROM marks WHERE category = 'Отечественные автомобили')
     AND type = 'Поступило дилеру')
    -
    (SELECT COALESCE(SUM(qty), 0) FROM availability 
     WHERE date <= '2021-01-01' 
     AND id_dealer IN (SELECT id_dealer FROM dealers WHERE address LIKE '%Москва%')
     AND id_car IN (SELECT id_car FROM marks WHERE category = 'Отечественные автомобили')
     AND type = 'Отдано покупателю'))
'''

result = pd.read_sql_query(query, conn)
print(result.iloc[0, 0])

conn.close()
