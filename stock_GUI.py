# This module contains the user interface and logic for a graphical user interface version of the stock manager program.
# The console version is used for this assignment.

from datetime import datetime
from os import path
from tkinter import *
from tkinter import ttk
from tkinter import messagebox, simpledialog, filedialog
import stock_data
from stock_class import Stock, DailyData
from utilities import display_stock_chart, sortStocks, sortDailyData


class StockApp:
    def __init__(self):
        self.stock_list = []
        if path.exists("stocks.db") == False:
            stock_data.create_database()
        self.root = Tk()
        self.root.title("Stock Manager")
        self.root.geometry("700x500")
        self.menubar = Menu(self.root)
        self.filemenu = Menu(self.menubar, tearoff=0)
        self.filemenu.add_command(label="Load", command=self.load)
        self.filemenu.add_command(label="Save", command=self.save)
        self.filemenu.add_separator()
        self.filemenu.add_command(label="Exit", command=self.root.destroy)
        self.webmenu = Menu(self.menubar, tearoff=0)
        self.webmenu.add_command(label="Scrape Data from Yahoo! Finance...", command=self.scrape_web_data)
        self.webmenu.add_command(label="Import CSV From Yahoo! Finance...", command=self.importCSV_web_data)
        self.chartmenu = Menu(self.menubar, tearoff=0)
        self.chartmenu.add_command(label="Show Chart", command=self.display_chart)
        self.menubar.add_cascade(label="File", menu=self.filemenu)
        self.menubar.add_cascade(label="Web", menu=self.webmenu)
        self.menubar.add_cascade(label="Chart", menu=self.chartmenu)
        self.root.config(menu=self.menubar)
        self.headingLabel = Label(self.root, text="Stock Manager", font=("Arial", 16))
        self.headingLabel.pack(pady=5)
        self.stockList = Listbox(self.root, height=6)
        self.stockList.pack(fill=X, padx=10)
        self.stockList.bind("<<ListboxSelect>>", self.update_data)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(expand=True, fill=BOTH, padx=10, pady=10)
        self.mainTab = Frame(self.notebook)
        self.historyTab = Frame(self.notebook)
        self.reportTab = Frame(self.notebook)
        self.notebook.add(self.mainTab, text="Main")
        self.notebook.add(self.historyTab, text="History")
        self.notebook.add(self.reportTab, text="Report")
        Label(self.mainTab, text="Symbol").grid(row=0, column=0)
        Label(self.mainTab, text="Name").grid(row=1, column=0)
        Label(self.mainTab, text="Shares").grid(row=2, column=0)
        self.addSymbolEntry = Entry(self.mainTab)
        self.addNameEntry = Entry(self.mainTab)
        self.addSharesEntry = Entry(self.mainTab)
        self.addSymbolEntry.grid(row=0, column=1)
        self.addNameEntry.grid(row=1, column=1)
        self.addSharesEntry.grid(row=2, column=1)
        Button(self.mainTab, text="Add Stock", command=self.add_stock).grid(row=3, column=1)
        Label(self.mainTab, text="Shares").grid(row=4, column=0)
        self.updateSharesEntry = Entry(self.mainTab)
        self.updateSharesEntry.grid(row=4, column=1)
        Button(self.mainTab, text="Buy", command=self.buy_shares).grid(row=5, column=0)
        Button(self.mainTab, text="Sell", command=self.sell_shares).grid(row=5, column=1)
        Button(self.mainTab, text="Delete", command=self.delete_stock).grid(row=5, column=2)
        self.dailyDataList = Text(self.historyTab)
        self.dailyDataList.pack(expand=True, fill=BOTH)
        self.stockReport = Text(self.reportTab)
        self.stockReport.pack(expand=True, fill=BOTH)
        self.root.mainloop()

    def load(self):
        self.stockList.delete(0, END)
        stock_data.load_stock_data(self.stock_list)
        sortStocks(self.stock_list)
        for stock in self.stock_list:
            self.stockList.insert(END, stock.symbol)
        messagebox.showinfo("Load Data", "Data Loaded")

    def save(self):
        stock_data.save_stock_data(self.stock_list)
        messagebox.showinfo("Save Data", "Data Saved")

    def update_data(self, evt):
        self.display_stock_data()

    def display_stock_data(self):
        if len(self.stockList.curselection()) == 0:
            return
        symbol = self.stockList.get(self.stockList.curselection())
        for stock in self.stock_list:
            if stock.symbol == symbol:
                self.headingLabel["text"] = stock.name + " - " + str(stock.shares) + " Shares"
                self.dailyDataList.delete("1.0", END)
                self.stockReport.delete("1.0", END)
                self.dailyDataList.insert(END, "- Date -   - Price -   - Volume -\n")
                self.dailyDataList.insert(END, "=================================\n")
                for daily_data in stock.DataList:
                    row = daily_data.date.strftime("%m/%d/%y") + "   " + "${:0,.2f}".format(daily_data.close) + "   " + str(daily_data.volume) + "\n"
                    self.dailyDataList.insert(END, row)
                self.stockReport.insert(END, "Report for: " + stock.symbol + " " + stock.name + "\n")
                self.stockReport.insert(END, "Shares: " + str(stock.shares) + "\n")
                if len(stock.DataList) == 0:
                    self.stockReport.insert(END, "*** No daily history.\n")
                else:
                    for daily_data in stock.DataList:
                        row = daily_data.date.strftime("%m/%d/%y") + "   " + str(daily_data.close) + "   " + str(daily_data.volume) + "\n"
                        self.stockReport.insert(END, row)

    def add_stock(self):
        new_stock = Stock(self.addSymbolEntry.get(), self.addNameEntry.get(), float(self.addSharesEntry.get()))
        self.stock_list.append(new_stock)
        sortStocks(self.stock_list)
        self.stockList.delete(0, END)
        for stock in self.stock_list:
            self.stockList.insert(END, stock.symbol)
        self.addSymbolEntry.delete(0, END)
        self.addNameEntry.delete(0, END)
        self.addSharesEntry.delete(0, END)

    def buy_shares(self):
        symbol = self.stockList.get(self.stockList.curselection())
        for stock in self.stock_list:
            if stock.symbol == symbol:
                stock.buy(float(self.updateSharesEntry.get()))
                self.headingLabel["text"] = stock.name + " - " + str(stock.shares) + " Shares"
        messagebox.showinfo("Buy Shares", "Shares Purchased")
        self.updateSharesEntry.delete(0, END)

    def sell_shares(self):
        symbol = self.stockList.get(self.stockList.curselection())
        for stock in self.stock_list:
            if stock.symbol == symbol:
                stock.sell(float(self.updateSharesEntry.get()))
                self.headingLabel["text"] = stock.name + " - " + str(stock.shares) + " Shares"
        messagebox.showinfo("Sell Shares", "Shares Sold")
        self.updateSharesEntry.delete(0, END)

    def delete_stock(self):
        if len(self.stockList.curselection()) == 0:
            return
        symbol = self.stockList.get(self.stockList.curselection())
        for stock in self.stock_list:
            if stock.symbol == symbol:
                self.stock_list.remove(stock)
                break
        self.stockList.delete(0, END)
        for stock in self.stock_list:
            self.stockList.insert(END, stock.symbol)
        messagebox.showinfo("Delete Stock", "Stock Deleted")

    def scrape_web_data(self):
        if len(self.stock_list) == 0:
            messagebox.showerror("No Stocks", "Add or load stocks before retrieving data.")
            return

        dateFrom = simpledialog.askstring("Starting Date", "Enter Starting Date (m/d/yy)")
        if dateFrom is None or dateFrom == "":
            return

        dateTo = simpledialog.askstring("Ending Date", "Enter Ending Date (m/d/yy)")
        if dateTo is None or dateTo == "":
            return

        try:
            recordCount = stock_data.retrieve_stock_web(dateFrom, dateTo, self.stock_list)
        except:
            messagebox.showerror("Cannot Get Data from Web", "Check Path for Edge Driver")
            return

    sortDailyData(self.stock_list)
    self.display_stock_data()
    messagebox.showinfo("Get Data From Web", str(recordCount) + " records retrieved")

    def importCSV_web_data(self):
        if len(self.stockList.curselection()) == 0:
            return
        symbol = self.stockList.get(self.stockList.curselection())
        filename = filedialog.askopenfilename(title="Select " + symbol + " File to Import", filetypes=[("Yahoo Finance! CSV", "*.csv")])
        if filename != "":
            stock_data.import_stock_web_csv(self.stock_list, symbol, filename)
            self.display_stock_data()
            messagebox.showinfo("Import Complete", symbol + " Import Complete")

    def display_chart(self):
        if len(self.stockList.curselection()) == 0:
            return
        symbol = self.stockList.get(self.stockList.curselection())
        display_stock_chart(self.stock_list, symbol)


def main():
    app = StockApp()


if __name__ == "__main__":
    main()
