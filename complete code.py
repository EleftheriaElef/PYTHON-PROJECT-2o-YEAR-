from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time
import os
import csv
import numpy as np
from tkinter import *
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import re
import csv




# Set up Selenium driver
def scrape_data():
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.get("https://www.coingecko.com/")
    time.sleep(5)  # wait for page to load

    rows = driver.find_elements(By.XPATH, "//table//tbody/tr")

    data = []
    for row in rows[:10]:  # this helps
        cols = row.find_elements(By.TAG_NAME, "td")
        try:
            CoinName = cols[2].find_element(By.TAG_NAME, "a").text
            CoinPrice = cols[4].text
            PriceChange1h = cols[5].text
            PriceChange24h = cols[6].text
            PriceChangeWeek = cols[7].text
            MarketCap = cols[10].text
            Volume24h = cols[9].text
            data.append([CoinName, CoinPrice, PriceChange1h, PriceChange24h, PriceChangeWeek, Volume24h, MarketCap])
        except Exception as e:
            print(f"Skipping row due to error: {e}")
            continue

    driver.quit()

    df = pd.DataFrame(data, columns=["Name of Coin", "Coin Price", "Price Change (1h)", "Price Change (24h)",
                                     "Price Change (Week)", "24 hour Volume", "Market Cap"])
    save_to_csv(df)
    print("Scraped data saved.")
    return data

# cvs file
def save_to_csv(df):
    filename = "cryptodata.csv"

    # Storing new data without overwriting old ones
    if os.path.exists(filename):
        df_old = pd.read_csv(filename)  # Old
        df_merged = pd.concat([df_old, df], ignore_index=True)  # Old with new
    else:
        df_merged = df  # New

    df_merged.to_csv("cryptodata.csv", index=False)
    print("Scraped data saved.")
    return "cryptodata.csv"

#download_from_csv("cryptodata.csv")
def download_from_csv(filename):
    list_name = list()
    list_USD = list()
    list_MarketCup = list()
    list_24h = list()
    list_Week = list()
    with open(filename) as csvfile:
        csv_reader = csv.reader(csvfile)
        for row in csv_reader:
            list_name.append(row[0])
            list_USD.append(row[1])
            list_MarketCup.append(row[6])
            list_24h.append(row[3])
            list_Week.append(row[4])
    return list_name, list_USD, list_MarketCup, list_24h, list_Week

def show_plot_on_gui(fig, container):
    for widget in container.winfo_children():
        widget.destroy()  # Clear old plot
    canvas = FigureCanvasTkAgg(fig, master=container)
    canvas.draw()
    canvas.get_tk_widget().pack()

#pie chart
def pie_chart(list_name, list_MarketCup, container):
    y = np.array(list_MarketCup[-5:])
    labels = list_name[1:6]
    colors = ['yellowgreen', 'orchid', 'skyblue', 'darkseagreen', 'gold']

    fig = Figure(figsize=(5, 4), dpi=100)
    ax = fig.add_subplot(111)
    ax.pie(y, labels=labels, colors=colors, autopct='%1.1f%%')
    ax.set_title("Strongest Crypto")

    show_plot_on_gui(fig, container)


def handle_data(list_USD,list_24h,list_MarketCup,list_name,list_Week):
    for i in range(len(list_name) - 1):
        list_USD[i + 1] = (list_USD[i + 1]).replace('$', '')
        list_USD[i + 1] = (list_USD[i + 1]).replace(',', '')
        list_USD[i+1] = (float(list_USD[i + 1]))

        list_24h[i + 1] = (list_24h[i + 1]).replace('%', '')
        list_24h[i + 1] =float(list_24h[i + 1])

        list_Week[i + 1] = (list_Week[i + 1]).replace('%', '')
        list_Week[i + 1] = float(list_Week[i + 1])

        list_MarketCup[i + 1] = (list_MarketCup[i + 1]).replace('$', '')
        list_MarketCup[i + 1] = (list_MarketCup[i + 1]).replace(',', '')
        list_MarketCup[i + 1]= float(list_MarketCup[i + 1])

    return list_USD, list_24h, list_MarketCup, list_Week

#bar chart
def bar_chart(list_name, USD, container):
    crypto = list_name[1:6]
    value = USD[-5:]

    fig = Figure(figsize=(5, 4), dpi=100)
    ax = fig.add_subplot(111)
    ax.bar(crypto, value, color='pink')
    ax.set_xlabel('Crypto')
    ax.set_ylabel('Price (USD)')
    ax.set_title('Strongest Cryptocurrencies')

    show_plot_on_gui(fig, container)


def line_chart(list_name, list_24h, list_Week, container):
    fig = Figure(figsize=(6, 4), dpi=100)
    ax = fig.add_subplot(111)
    change24h = list_24h[-5:]
    changeWeek = list_Week[-5:]
    names = list_name[1:6]
    colors = ['yellowgreen', 'orchid', 'skyblue', 'darkseagreen', 'gold']

    for i in range(5):
        ax.plot(['24h', '7d'], [change24h[i], changeWeek[i]], marker='o', linestyle='-', label=names[i],
                color=colors[i])

    ax.set_ylim(-10, 10)
    ax.set_title('Price Change (24h and 7d)')
    ax.set_ylabel('Change in Price (%)')
    ax.axhline(0, color='silver', linestyle='--')
    ax.grid(True)
    ax.set_xlabel('from 24h to 7d')
    ax.legend()

    show_plot_on_gui(fig, container)

#main window
root = Tk() #creates main application window
root.title("Crypto Data") #sets the window title
root.configure(bg="PaleVioletRed1") #sets application background colour
screen_width = root.winfo_screenwidth()  #gets the width and height of users screen
screen_height = root.winfo_screenheight()
root.geometry(f"{screen_width}x{screen_height}") #adjust the window to the users screen

#APP STYLE
style = ttk.Style()
style.theme_use("alt")

# Styles general background and text colour
style.configure("Treeview", #changes the style of the table
    background="#ffe4f1",     # table background
    foreground="black",       # text color
    fieldbackground="#ffe4f1",# empty space bg
    rowheight=30) #adjusts row height to prevent errors

#Styles the header of the table
style.configure("Treeview.Heading",
    background="hot pink", #header background
    foreground="white", #header text
    font=("Segoe UI", 10, "bold")) #header font

#Styles row color
style.map("Treeview",
    background=[("selected", "deeppink")], #text background
    foreground=[("selected", "white")]) , #text colour

#Scrollable Canvas Setup
#creates the main canva area
main_canvas = Canvas(root, bg="PaleVioletRed1", highlightthickness=0)
main_canvas.pack(side='left', fill="both", expand=True) #fill window and expand when resizing

#Adds vertical scrollbar to the right side
scrollbar = Scrollbar(root, orient='vertical', command=main_canvas.yview)
scrollbar.pack(side='right', fill='y')

#Links canvas scroll command to the scrollbar
main_canvas.configure(yscrollcommand=scrollbar.set)

#Enables scrolling with mouse wheel
def enable_mousewheel(event):
    main_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
main_canvas.bind_all("<MouseWheel>", enable_mousewheel)

#CReates frame inside the canvas that will contain the GUI components
scrollable_frame = Frame(main_canvas, bg="PaleVioletRed1")
#Adds frane to the canva
main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")

#Updates scroll region whenever resizing
def update_region(event):
    main_canvas.configure(scrollregion=main_canvas.bbox("all"))
scrollable_frame.bind("<Configure>", update_region)

#GUI Components Inside Scrollable Frame
frame = Frame(scrollable_frame) #Container frame for the table
frame.pack(padx=10, pady=10)

#Costumises Labels
status_label = Label(scrollable_frame, text="", fg="hot pink", bg="PaleVioletRed1")
status_label.pack(padx=10, pady=10)

data_table = ttk.Treeview(frame) #Creates data table
data_table.pack(padx=10, pady=10, anchor="center", expand=True)

#Adds label for instructions
e = Label(scrollable_frame, text="Press button to show data", bg="pink", fg="deep pink", width=40)
e.pack(pady=5)

#Creates and costumises scrape button
scrape_button = Button(scrollable_frame,
                text="Scrape data",
                fg="#ffe4f1", bg="#d81b60" ,
                activebackground="pink",
                activeforeground="#d81b60")
scrape_button.pack(pady=10)

#Creates and Costumizes button to show coin data
show_data_button = Button(scrollable_frame,
                text="Show Coin Data",
                fg="#ffe4f1",
                bg="#d81b60",
                activebackground="pink",
                activeforeground="#d81b60")

#Coin Selection Variable
coin_var = StringVar(root)
coin_var.set("Select a coin") #Sets default value before coins are loaded

#Creates and costumizes label that prints coin data
selected_coin_label = Label(scrollable_frame,
                    text="",
                    fg="DeepPink4",
                    font=("Times New Roman", 16 , "bold" ),
                    justify='left',
                    bg="PaleVioletRed1")
selected_coin_label.pack(pady=5)

#Creates and Costumizes button to export data in new file
export_data_button = Button(scrollable_frame,
                    text="Export data in a new csv file",
                    fg="#ffe4f1",
                    bg="#d81b60" ,
                    activebackground="pink",
                    activeforeground="#d81b60")
export_data_button.pack(pady=5)

#Creates frame for the graphs
graph_frame = Frame(scrollable_frame, bg="deeppink")
graph_frame.pack(pady=10)

#Creates and costumizes button to show data
graph_button = Button(scrollable_frame,
                text="Show Graph",
                fg="#ffe4f1",
                bg="#d81b60")
graph_button.pack(pady=5)

#Graph type dropdown options
graph_type = ["Pie Chart", "Bar Chart", "Line Chart"]
graph_var = StringVar(root)
graph_var.set("Select a graph type") #Reset default

#Dropdown menu for graph selection
graph_menu = OptionMenu(scrollable_frame, graph_var, *graph_type) #Dropdown to choose graph type
graph_menu.pack(pady=5)


#Functions
def scrape_button_click(): #Function for Scrape Button click
    #Updates status label to show that scraping has started
    status_label.config(text="Scraping started..." , fg="DeepPink4")
    root.update_idletasks() #Force immediate GUI update

    data = scrape_data() #calls scraping function and displays data
    show_table(data) #updates table with new data

    #extracts coin name for drop down list
    coin_names = [row[0] for row in data]

    #removes option menu if it already exists
    global option_menu
    try:
        option_menu.destroy()
    except:
        pass

    #Recreates coin names with new coin name data
    global coin_var
    coin_var = StringVar(root)
    coin_var.set("Select a coin")
    option_menu = OptionMenu(scrollable_frame, coin_var, *coin_names)

    #Function for when coin data is clicked
    def show_data_click():
        show_selected_coin_data(data)

    #assigns function to data and displays it
    show_data_button.config(command=show_data_click)
    show_data_button.pack(pady=5)
    option_menu.pack(pady=5)
    status_label.config(text="Scraping complete.")

#assigns function to scrape button
scrape_button.config(command=scrape_button_click)


#Function to show data on the table
def show_table(data):
    #clears existing table data
    for i in data_table.get_children():
        data_table.delete(i)

    #Defines table column headers
    columns = ["Name", "Price", "1h %", "24h %", "Week %", "24h Volume", "Market Cap"]
    data_table["columns"] = columns
    data_table["show"] = "headings"

    #costumizea columns
    for col in columns:
        data_table.heading(col, text=col)
        data_table.column(col, width=100, anchor="center")

    #insert each row of data in table
    for row in data:
        data_table.insert("", "end", values=row)

#Function to display selected coin data
def show_selected_coin_data(data):
    selected_coin = coin_var.get() #get selected coin from dropdown
    for row in data:
        if row[0] == selected_coin:
            #fromats and shows data
            text = (
                f"Name: {row[0]}\n"
                f"Price: {row[1]}\n"
                f"1h Change: {row[2]}\n"
                f"24h Change: {row[3]}\n"
                f"Week Change: {row[4]}\n"
                f"24h Volume: {row[5]}\n"
                f"Market Cap: {row[6]}"
            )
            selected_coin_label.config(text=text)
            return
    #show text if coin not found
    selected_coin_label.config(text="Coin not found.")

#Function to show graph
def show_graph():
    graph_type = graph_var.get()
    filename = "cryptodata.csv"

    #Loads data from csv file
    list_name, list_USD, list_MarketCup, list_24h, list_Week = download_from_csv(filename)
    list_USD, list_24h, list_MarketCup, list_Week = handle_data(list_USD, list_24h, list_MarketCup, list_name, list_Week)

    for widget in graph_frame.winfo_children():
        widget.destroy()  #clears any previous graph widgets

    #Displays the right chart
    if graph_type == "Pie Chart":
        pie_chart(list_name, list_MarketCup, graph_frame)
    elif graph_type == "Bar Chart":
        bar_chart(list_name, list_USD, graph_frame)
    elif graph_type == "Line Chart":
        line_chart(list_name, list_24h, list_Week, graph_frame)
    else:
        status_label.config(text="Please select a graph type" ,  fg="#ffe4f1")


#Assign function to show the graph
graph_button.config(command=show_graph)

#Function to export new data in new file
def export_data_in_a_new_csv_file():
    csv_path = "cryptodata.csv"
    new_csv_path = "new_cryptodata.csv"

    try:
        if os.path.exists(csv_path):
            df = pd.read_csv(csv_path)
            df.to_csv(new_csv_path, index=False)
            status_label.config(text="Data saved in a new CSV file.")
        else:
            status_label.config(text="No 'cryptodata.csv' file found to export.")
    except Exception as e:
        status_label.config(text=f"Error exporting data: {str(e)}")

#assigns function to button
export_data_button.config(command=export_data_in_a_new_csv_file)


#Main Loop
root.mainloop()



class ChatBot:
    print("ChatBot:")
    negative_res=['no','nope','no sorry','not']
    exit_com=['quit','exit','bye','good bye']


    def __init__(self):
        self.name = ""
        self.coin_database = {}
        self.support_responses = {
                'ask_about_coins': r'.*\bcoins\b.*',
                'coin_data': r'.*\bdata\b.*',
                'cryptocurrency': r'.*\bcryptocurrency\b.*',
                'coin_names': r'.*\bnames\b.*',
                'coin_24h': r'.*\b24h change\b.*',
                'coin_7d': r'.*\b7d change\b.*',
                'coin_volume': r'.*\b24h volume\b.*',
                'coin_market_cap': r'.*\bmarket\s+cap\b.*',
                'strongest_coin': r'.*\bstrongest\b.*',
                'weakest_coin': r'.*\bweakest\b.*',
                #'general_query': r'.*\how.*help\b.*',
            }
        self.load_coin_data("cryptodata.csv")  # edw mpainei to arxeio me ta data



    def known_response(self, user_input):
        for pattern in self.support_responses.values():
            if re.search(pattern, user_input, re.IGNORECASE):
                return True
        return False



    def greet(self): #how the conversation start
        self.name = input("Hello, I'm Chatbot, what's your name?\n")
        help = input(f"Hi {self.name}, how can I help you?\n")
        if help.lower() in self.negative_res:
            print("Okay have a nice day!\n")
            return #end of discussion
        self.chat()


    def exit(self, reply): #how conversation finish
            for command in self.exit_com:
                if command in reply.lower():
                    print(f"Goodbye, {self.name}")
                    return True
            return False





    def chat(self): #line 2
            reply = input("How can i help you?\n").lower()
            while not self.exit(reply):  # an den theloume na termatisei
                reply = input(self.match_reply(reply))


    def match_reply(self, reply): #the matching responses
            for intent, regular_ex in self.support_responses.items():
                find_match = re.search(regular_ex, reply)
                if find_match and intent == 'ask_about_coins':
                    return self.ask_about_coins()
                elif find_match and intent == 'coin_data':
                    return self.coin_data()
                elif find_match and intent == 'cryptocurrency':
                    return self.cryptocurrency()
                elif find_match and intent == 'coin_names':
                    return self.coin_names()
                elif find_match and intent == 'coin_24h':
                    return self.coin_24h()
                elif find_match and intent == 'coin_7d':
                    return self.coin_7d()
                elif find_match and intent == 'coin_volume':
                    return self.coin_volume()
                elif find_match and intent == 'coin_market_cap':
                    return self.coin_market_cap()
                elif find_match and intent == 'strongest_coin':
                    return self.strongest_coin()
                elif find_match and intent == 'weakest_coin':
                    return self.weakest_coin()
            return self.no_match_reply()


    def load_coin_data(self, filepath):
        self.coin_database = {}
        try:
            with open(filepath, mode='r', newline='', encoding='utf-8') as file:
                reader = csv.reader(file)
                rows = list(reader)

                header_map = {
                    'Coin Price': 'price',
                    'Price Change (24h)': '24h',
                    'Price Change (Week)': '7d',
                    '24 hour Volume': 'volume',
                    'Market Cap': 'market cap'
                }

                raw_headers = rows[0]
                headers = [header_map.get(h.strip(), None) for h in raw_headers[1:]]

                for row in rows[1:]:
                    coin_name = row[0].split('\n')[0].strip().lower()
                    data = {
                        headers[i]: row[i + 1].strip()
                        for i in range(len(headers))
                        if headers[i] is not None and i + 1 < len(row)
                    }
                    self.coin_database[coin_name] = data



        except FileNotFoundError:
            print(f"File '{filepath}' not found.")


#the script
    def ask_about_coins(self):
        coin_input = input("In which coin are you interested(please enter the full name)?\n").lower()
        if coin_input in self.negative_res or self.exit(coin_input):
            return "Okay, ending coin lookup."

        if coin_input in self.coin_database:
            data = self.coin_database[coin_input]
            return (f"{coin_input.capitalize()} Data:\n"
                    f"Price: {data['price']}\n"
                    f"24h Change: {data['24h']}\n"
                    f"7d Change: {data['7d']}\n"
                    "If you want data for other coins type 'coins'\n")
        else:
            return "I have no data for that coin. Please try again. Type 'coins'."


    def coin_data(self):
        return (
            "We collect a variety of information about each coin. Specifically our data contains information about the price of each coin in United States Dollar,\n"
            "Market Cap, 24h volume and last but not least 24h and 7d changes in percentage.\n  ")


    def cryptocurrency(self):
        return ("Cryptocurrencies are digital tokens. They are a type of digital currency that allows people to make payments directly to each other through an online system.\n"
            "Cryptocurrencies have no legislated or intrinsic value; they are simply worth what people are willing to pay for them in the market.\n")


    def coin_names(self):
        names=list(self.coin_database.keys())
        return (f"The coins we are looking at are:\n"
                f"{names}.\n")


    def coin_24h(self):
            return ("24H Change is the price change of a cryptocurrency or non-fungible token (NFT) within a 24-hour time frame.\n"
                    "In those 24 hours, cryptocurrency assets can see large or small price movements\n")


    def coin_7d(self):
        return (
        "7D refers to the price change of a cryptocurrency over the past seven days, often expressed as a percentage.\n "
        "In crypto trading, 7D provides insights into medium-term trends and helps investors assess performance beyond daily fluctuations.\n")


    def coin_volume(self):
        return "24H Volume is the amount of buying and selling of a cryptocurrency asset that takes place over a 24-hour period.\n"


    def coin_market_cap(self):
        return "Market capitalisation, or Market Cap, refers to the total value of the coins or tokens generated by a cryptocurrency.\n"


    def strongest_coin(self):
        strongest_key = next(iter(self.coin_database))
        return f"Currently according to my data the strongest coin is {strongest_key}. If you need more information i suggest you try our app.\n"



    def weakest_coin(self):
        weakest_coin=list(self.coin_database.keys())[-1]  #python 3.7 kai epeita
        return f"According to my data the weakest coin is {weakest_coin} but i don't have a full update in all cryptos.\n"



    def no_match_reply(self):
        return "Sorry I didn't understand what you are looking for. Ask again.\n"


# Run the bot
#if __name__ == "__main__":
bot = ChatBot()
bot.greet()
