import pandas as pd

availability = pd.read_excel('23.03.xlsx', sheet_name='наличие')
marks = pd.read_excel('23.03.xlsx', sheet_name='марки')
dealers = pd.read_excel('23.03.xlsx', sheet_name='дилеры')

availability['Дата'] = pd.to_datetime(availability['Дата'])

moscow_dealers = dealers[dealers['Адрес'].str.contains('Москва')]['ID дилера'].tolist()
domestic_cars = marks[marks['Категория'] == 'Отечественные автомобили']['ID машины'].tolist()

def stock_on_date(date):
    ops = availability[
        (availability['Дата'] <= date) &
        (availability['ID дилера'].isin(moscow_dealers)) &
        (availability['ID машины'].isin(domestic_cars))
    ]
    received = ops[ops['Тип операции'] == 'Поступило дилеру']['Количество'].sum()
    sold = ops[ops['Тип операции'] == 'Отдано покупателю']['Количество'].sum()
    return received - sold

stock_2021 = stock_on_date('2021-01-01')
stock_2022 = stock_on_date('2022-01-01')
result = stock_2022 - stock_2021

print(f"Прирост: {result}")