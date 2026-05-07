# This module contains the functions used by console and GUI programs to manage stock data.

import sqlite3
import csv
import time
from datetime import datetime
from stock_class import Stock, DailyData
from utilities import sortDailyData
from selenium import webdriver
from selenium.webdriver.edge.options import Options
from bs4 import BeautifulSoup


DB_NAME = "stocks.db"


def create_database():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    createStockTableCmd = """CREATE TABLE IF NOT EXISTS stocks (
                            symbol TEXT NOT NULL PRIMARY KEY,
                            name TEXT,
                            shares REAL
                        );"""
    createDailyDataTableCmd = """CREATE TABLE IF NOT EXISTS dailyData (
                                symbol TEXT NOT NULL,
                                date TEXT NOT NULL,
                                price REAL NOT NULL,
                                volume REAL NOT NULL,
                                PRIMARY KEY (symbol, date)
                        );"""
    cur.execute(createStockTableCmd)
    cur.execute(createDailyDataTableCmd)
    conn.commit()
    conn.close()


def save_stock_data(stock_list):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("DELETE FROM dailyData;")
    cur.execute("DELETE FROM stocks;")

    insertStockCmd = """INSERT INTO stocks
                        (symbol, name, shares)
                        VALUES
                        (?, ?, ?);"""
    insertDailyDataCmd = """INSERT INTO dailyData
                            (symbol, date, price, volume)
                            VALUES
                            (?, ?, ?, ?);"""

    for stock in stock_list:
        cur.execute(insertStockCmd, (stock.symbol, stock.name, stock.shares))
        for daily_data in stock.DataList:
            insertValues = (
                stock.symbol,
                daily_data.date.strftime("%m/%d/%y"),
                daily_data.close,
                daily_data.volume
            )
            cur.execute(insertDailyDataCmd, insertValues)

    conn.commit()
    conn.close()


def load_stock_data(stock_list):
    stock_list.clear()
    conn = sqlite3.connect(DB_NAME)
    stockCur = conn.cursor()

    stockCur.execute("SELECT symbol, name, shares FROM stocks;")
    stockRows = stockCur.fetchall()

    for row in stockRows:
        new_stock = Stock(row[0], row[1], row[2])
        dailyDataCur = conn.cursor()
        dailyDataCur.execute(
            "SELECT date, price, volume FROM dailyData WHERE symbol=?;",
            (new_stock.symbol,)
        )
        dailyDataRows = dailyDataCur.fetchall()

        for dailyRow in dailyDataRows:
            daily_data = DailyData(
                datetime.strptime(dailyRow[0], "%m/%d/%y"),
                float(dailyRow[1]),
                float(dailyRow[2])
            )
            new_stock.add_data(daily_data)

        stock_list.append(new_stock)

    conn.close()
    sortDailyData(stock_list)


def retrieve_stock_web(dateStart, dateEnd, stock_list):
    dateFrom = str(int(time.mktime(time.strptime(dateStart, "%m/%d/%y"))))
    dateTo = str(int(time.mktime(time.strptime(dateEnd, "%m/%d/%y"))))
    recordCount = 0

    for stock in stock_list:
        stockSymbol = stock.symbol.upper()
        url = (
            "https://finance.yahoo.com/quote/" + stockSymbol +
            "/history?period1=" + dateFrom +
            "&period2=" + dateTo +
            "&interval=1d&filter=history&frequency=1d"
        )

        options = Options()
        options.add_experimental_option("excludeSwitches", ["enable-logging"])

        try:
            driver = webdriver.Edge(options=options)
            driver.implicitly_wait(60)
            driver.get(url)
            time.sleep(5)
            soup = BeautifulSoup(driver.page_source, "html.parser")
        except Exception:
            raise RuntimeWarning("Edge Driver Not Found")
        finally:
            try:
                driver.quit()
            except Exception:
                pass

        beforeCount = recordCount
        dataRows = soup.find_all("tr")

        for row in dataRows:
            td = row.find_all("td")
            rowList = [i.text.strip() for i in td]

            if len(rowList) == 7:
                try:
                    closePrice = rowList[4].replace(",", "")
                    volume = rowList[6].replace(",", "")

                    if closePrice != "-" and volume != "-":
                        daily_data = DailyData(
                            datetime.strptime(rowList[0], "%b %d, %Y"),
                            float(closePrice),
                            float(volume)
                        )
                        stock.add_data(daily_data)
                        recordCount = recordCount + 1
                except Exception:
                    pass

        if recordCount == beforeCount:
            recordCount = recordCount + retrieve_stock_web_csv_download(dateFrom, dateTo, stock)

    sortDailyData(stock_list)
    return recordCount


def retrieve_stock_web_csv_download(dateFrom, dateTo, stock):
    import urllib.request

    recordCount = 0
    url = (
        "https://query1.finance.yahoo.com/v7/finance/download/" +
        stock.symbol.upper() +
        "?period1=" + dateFrom +
        "&period2=" + dateTo +
        "&interval=1d&events=history&includeAdjustedClose=true"
    )

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            csvText = response.read().decode("utf-8").splitlines()
    except Exception:
        return 0

    datareader = csv.reader(csvText, delimiter=",")

    try:
        next(datareader)
    except Exception:
        return 0

    for row in datareader:
        if len(row) >= 7 and row[4] != "null" and row[6] != "null":
            try:
                daily_data = DailyData(
                    datetime.strptime(row[0], "%Y-%m-%d"),
                    float(row[4]),
                    float(row[6])
                )
                stock.add_data(daily_data)
                recordCount = recordCount + 1
            except Exception:
                pass

    return recordCount


def import_stock_web_csv(stock_list, symbol, filename):
    recordCount = 0
    symbol = symbol.upper()

    for stock in stock_list:
        if stock.symbol.upper() == symbol:
            with open(filename, newline="") as stockdata:
                datareader = csv.reader(stockdata, delimiter=",")
                next(datareader)

                for row in datareader:
                    if len(row) >= 7 and row[4] != "null" and row[6] != "null":
                        daily_data = DailyData(
                            datetime.strptime(row[0], "%Y-%m-%d"),
                            float(row[4]),
                            float(row[6])
                        )
                        stock.add_data(daily_data)
                        recordCount = recordCount + 1

            sortDailyData(stock_list)
            return recordCount

    raise RuntimeWarning("Stock Symbol Not Found")


def main():
    print("This module will handle data storage and retrieval.")


if __name__ == "__main__":
    main()