# This module contains the user interface and logic for a console-based version of the stock manager program.

from datetime import datetime
from os import path
from stock_class import Stock, DailyData
from utilities import clear_screen, display_stock_chart, sortStocks, sortDailyData
import stock_data


def pause():
    input("Press Enter to Continue")


def print_stock_symbols(stock_list):
    for stock in stock_list:
        print(stock.symbol, end="   ")


def find_stock(stock_list, symbol):
    for stock in stock_list:
        if stock.symbol == symbol.upper():
            return stock
    return None


def main_menu(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Stock Analyzer ---")
        print("1 - Manage Stocks (Add, Update, Delete, List)")
        print("2 - Add Daily Stock Data (Date, Price, Volume)")
        print("3 - Show Report")
        print("4 - Show Chart")
        print("5 - Manage Data (Save, Load, Retrieve)")
        print("0 - Exit Program")
        option = input("Enter Menu Option: ")
        while option not in ["1", "2", "3", "4", "5", "0"]:
            clear_screen()
            print("*** Invalid Option - Try again ***")
            print("Stock Analyzer ---")
            print("1 - Manage Stocks (Add, Update, Delete, List)")
            print("2 - Add Daily Stock Data (Date, Price, Volume)")
            print("3 - Show Report")
            print("4 - Show Chart")
            print("5 - Manage Data (Save, Load, Retrieve)")
            print("0 - Exit Program")
            option = input("Enter Menu Option: ")
        if option == "1":
            manage_stocks(stock_list)
        elif option == "2":
            add_stock_data(stock_list)
        elif option == "3":
            display_report(stock_list)
        elif option == "4":
            display_chart(stock_list)
        elif option == "5":
            manage_data(stock_list)
        else:
            clear_screen()
            print("Goodbye")


def manage_stocks(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Manage Stocks ---")
        print("1 - Add Stock")
        print("2 - Update Shares")
        print("3 - Delete Stock")
        print("4 - List Stocks")
        print("0 - Exit Manage Stocks")
        option = input("Enter Menu Option: ")
        while option not in ["1", "2", "3", "4", "0"]:
            clear_screen()
            print("*** Invalid Option - Try again ***")
            print("Manage Stocks ---")
            print("1 - Add Stock")
            print("2 - Update Shares")
            print("3 - Delete Stock")
            print("4 - List Stocks")
            print("0 - Exit Manage Stocks")
            option = input("Enter Menu Option: ")
        if option == "1":
            add_stock(stock_list)
        elif option == "2":
            update_shares(stock_list)
        elif option == "3":
            delete_stock(stock_list)
        elif option == "4":
            list_stocks(stock_list)
        else:
            print("Returning to Main Menu")


def add_stock(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Add Stock ---")
        symbol = input("Enter Ticker Symbol: ").upper()
        name = input("Enter Company Name: ").upper()
        shares = float(input("Enter Number of Shares: "))
        stock_list.append(Stock(symbol, name, shares))
        sortStocks(stock_list)
        option = input("Stock Added - Enter 0 to Stop: ")


def update_shares(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Update Shares ---")
        print("1 - Buy Shares")
        print("2 - Sell Shares")
        print("0 - Exit Update Shares")
        option = input("Enter Menu Option: ")
        while option not in ["1", "2", "0"]:
            clear_screen()
            print("*** Invalid Option - Try again ***")
            print("Update Shares ---")
            print("1 - Buy Shares")
            print("2 - Sell Shares")
            print("0 - Exit Update Shares")
            option = input("Enter Menu Option: ")
        if option == "1":
            buy_stock(stock_list)
        elif option == "2":
            sell_stock(stock_list)


def buy_stock(stock_list):
    clear_screen()
    print("Buy Shares ---")
    print("Stock List: [", end="")
    print_stock_symbols(stock_list)
    print("]")
    symbol = input("Which stock do you want to buy?: ").upper()
    stock = find_stock(stock_list, symbol)
    if stock is not None:
        shares = float(input("How many shares do you want to buy?: "))
        stock.buy(shares)
    else:
        print("Stock not found.")
    pause()


def sell_stock(stock_list):
    clear_screen()
    print("Sell Shares ---")
    print("Stock List: [", end="")
    print_stock_symbols(stock_list)
    print("]")
    symbol = input("Which stock do you want to sell?: ").upper()
    stock = find_stock(stock_list, symbol)
    if stock is not None:
        shares = float(input("How many shares do you want to sell?: "))
        stock.sell(shares)
    else:
        print("Stock not found.")
    pause()


def delete_stock(stock_list):
    clear_screen()
    print("Delete Stock ---")
    print("Stock List: [", end="")
    print_stock_symbols(stock_list)
    print("]")
    symbol = input("Which stock do you want to delete?: ").upper()
    stock = find_stock(stock_list, symbol)
    if stock is not None:
        stock_list.remove(stock)
        print("Stock Deleted")
    else:
        print("Stock not found.")
    pause()


def list_stocks(stock_list):
    clear_screen()
    print("Stock List ----")
    print("SYMBOL          NAME                 SHARES")
    print("===========================================")
    for stock in stock_list:
        print(f"{stock.symbol:<15}{stock.name:<21}{stock.shares}")
    print()
    pause()


def add_stock_data(stock_list):
    clear_screen()
    print("Add Daily Stock Data ----")
    print("Stock List: [", end="")
    print_stock_symbols(stock_list)
    print("]")
    symbol = input("Which stock do you want to use?: ").upper()
    stock = find_stock(stock_list, symbol)
    if stock is None:
        print("Stock not found.")
        pause()
        return
    print("Ready to add data for: ", stock.symbol)
    print("Enter Data Separated by Commas - Do Not use Spaces")
    print("Enter a Blank Line to Quit")
    print("Enter Date,Price,Volume")
    print("Example: 8/28/20,47.85,10550")
    data = input("Enter Date,Price,Volume: ")
    while data != "":
        try:
            values = data.split(",")
            daily_data = DailyData(datetime.strptime(values[0], "%m/%d/%y"), float(values[1]), float(values[2]))
            stock.add_data(daily_data)
        except:
            print("Invalid data. Try again.")
        data = input("Enter Date,Price,Volume: ")
    sortDailyData(stock_list)


def display_report(stock_list):
    clear_screen()
    print("Stock Report ---")
    for stock in stock_list:
        print("Report for: ", stock.symbol, stock.name)
        print("Shares: ", stock.shares)
        if len(stock.DataList) == 0:
            print("*** No daily history.")
        else:
            print("Date          Price        Volume")
            print("=================================")
            for daily_data in stock.DataList:
                print(f"{daily_data.date.strftime('%m/%d/%y'):<13}{daily_data.close:<13.2f}{daily_data.volume:.0f}")
        print()
    print("--- Report Complete ---")
    pause()


def display_chart(stock_list):
    clear_screen()
    print("Stock List: [", end="")
    print_stock_symbols(stock_list)
    print("]")
    symbol = input("Which stock do you want to use?: ").upper()
    display_stock_chart(stock_list, symbol)
    pause()


def manage_data(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Manage Data ---")
        print("1 - Save Data to Database")
        print("2 - Load Data from Database")
        print("3 - Retrieve Data from Web")
        print("4 - Import from CSV File")
        print("0 - Exit Manage Data")
        option = input("Enter Menu Option: ")
        while option not in ["1", "2", "3", "4", "0"]:
            clear_screen()
            print("*** Invalid Option - Try again ***")
            print("Manage Data ---")
            print("1 - Save Data to Database")
            print("2 - Load Data from Database")
            print("3 - Retrieve Data from Web")
            print("4 - Import from CSV File")
            print("0 - Exit Manage Data")
            option = input("Enter Menu Option: ")
        if option == "1":
            stock_data.save_stock_data(stock_list)
            print("--- Data Saved to Database ---")
            pause()
        elif option == "2":
            stock_data.load_stock_data(stock_list)
            print("--- Data Loaded from Database ---")
            pause()
        elif option == "3":
            retrieve_from_web(stock_list)
        elif option == "4":
            import_csv(stock_list)


def retrieve_from_web(stock_list):
    clear_screen()
    print("Retrieving Stock Data from Yahoo! Finance ---")
    print("This will retrieve data from all stocks in your stock list.")
    dateStart = input("Enter starting date: (MM/DD/YY): ")
    dateEnd = input("Enter ending date: (MM/DD/YY): ")
    try:
        recordCount = stock_data.retrieve_stock_web(dateStart, dateEnd, stock_list)
        print("Records Retrieved: ", recordCount)
    except Exception as error:
        print("Cannot retrieve data from web.")
        print(error)
    pause()


def import_csv(stock_list):
    clear_screen()
    print("Import Stock Data from CSV File ---")
    print("Stock List: [", end="")
    print_stock_symbols(stock_list)
    print("]")
    symbol = input("Enter Stock Symbol: ").upper()
    filename = input("Enter CSV Filename with Full Path: ")
    try:
        recordCount = stock_data.import_stock_web_csv(stock_list, symbol, filename)
        print("Records Retrieved: ", recordCount)
    except Exception as error:
        print("Import failed.")
        print(error)
    pause()


def main():
    if path.exists("stocks.db") == False:
        stock_data.create_database()
    stock_list = []
    main_menu(stock_list)


if __name__ == "__main__":
    main()
