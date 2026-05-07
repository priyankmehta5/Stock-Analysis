# Helper functions for the stock analysis program.

import matplotlib.pyplot as plt
from os import system, name


def clear_screen():
    if name == "nt":
        _ = system("cls")
    else:
        _ = system("clear")


def sortStocks(stock_list):
    stock_list.sort(key=lambda stock: stock.symbol)


def sortDailyData(stock_list):
    for stock in stock_list:
        stock.DataList.sort(key=lambda daily_data: daily_data.date)


def display_stock_chart(stock_list, symbol):
    selected_stock = None
    for stock in stock_list:
        if stock.symbol == symbol.upper():
            selected_stock = stock
            break
    if selected_stock is None:
        print("Stock symbol not found.")
        return
    if len(selected_stock.DataList) == 0:
        print("No daily history to chart.")
        return
    sortDailyData(stock_list)
    dates = []
    prices = []
    for daily_data in selected_stock.DataList:
        dates.append(daily_data.date.strftime("%Y-%m-%d"))
        prices.append(daily_data.close)
    plt.figure()
    plt.plot(dates, prices)
    plt.title(selected_stock.name)
    plt.xlabel("Date")
    plt.ylabel("Price")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.show()
