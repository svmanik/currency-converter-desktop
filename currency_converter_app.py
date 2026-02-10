import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os
from datetime import datetime

# ---------------- CONFIG ----------------
BASE_URL = "https://v6.exchangerate-api.com/v6"
CACHE_FILE = "rates_cache.json"
CONFIG_FILE = "config.json"

CURRENCIES = [
    "EUR", "KWD", "USD", "GBP", "INR", "SAR", "QAR", "OMR", "AED"
]

# ---------------- LOAD API KEY ----------------
def load_api_key():
    if not os.path.exists(CONFIG_FILE):
        messagebox.showerror(
            "Missing Config",
            "config.json not found.\nAdd your API key."
        )
        raise SystemExit

    with open(CONFIG_FILE, "r") as f:
        return json.load(f).get("API_KEY")

API_KEY = load_api_key()

# ---------------- APP ----------------
class CurrencyConverterApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Live Currency Converter")
        self.root.geometry("480x360")
        self.root.resizable(False, False)

        self.dark_mode = False

        self.style = ttk.Style()
        self.style.theme_use("default")

        # 🔑 MUST exist before apply_theme()
        self.tk_labels = []
        self.tk_buttons = []
        self.tk_entries = []

        self.create_ui()
        self.apply_theme()


    # ---------------- UI ----------------
    def create_ui(self):
        self.container = tk.Frame(self.root)
        self.container.pack(fill="both", expand=True, padx=15, pady=10)

        # Header
        header = tk.Frame(self.container)
        header.grid(row=0, column=0, columnspan=3, sticky="ew")

        self.title_label = tk.Label(
            header, text="💱 Live Currency Converter",
            font=("Arial", 15, "bold")
        )
        self.title_label.pack(side="left")

        self.dark_btn = tk.Button(
            header, text="🌙", width=3, command=self.toggle_dark_mode
        )
        self.dark_btn.pack(side="right")

        # Amount
        tk.Label(self.container, text="Amount").grid(row=1, column=0, sticky="w", pady=8)
        self.amount_entry = tk.Entry(self.container, width=20)
        self.amount_entry.grid(row=1, column=1, columnspan=2, sticky="w")

        # From currency
        tk.Label(self.container, text="From").grid(row=2, column=0, sticky="w", pady=8)
        self.from_currency = ttk.Combobox(
            self.container, values=CURRENCIES, width=17
        )
        self.from_currency.grid(row=2, column=1, sticky="w")
        self.from_currency.set("USD")

        # Swap button (right side)
        self.swap_btn = tk.Button(
            self.container, text="↔", width=3, command=self.swap_currencies
        )
        self.swap_btn.grid(row=2, column=2, padx=5)

        # To currency
        tk.Label(self.container, text="To").grid(row=3, column=0, sticky="w", pady=8)
        self.to_currency = ttk.Combobox(
            self.container, values=CURRENCIES, width=17
        )
        self.to_currency.grid(row=3, column=1, sticky="w")
        self.to_currency.set("EUR")

        # Convert button
        self.convert_btn = tk.Button(
            self.container, text="Convert", width=20,
            command=self.convert_currency
        )
        self.convert_btn.grid(row=4, column=0, columnspan=3, pady=12)

        # Result
        self.result_label = tk.Label(
            self.container, text="Result will appear here",
            font=("Arial", 12, "bold")
        )
        self.result_label.grid(row=5, column=0, columnspan=3, pady=8)

        # Status
        self.status_label = tk.Label(
            self.container, text="Status: Waiting", font=("Arial", 9)
        )
        self.status_label.grid(row=6, column=0, columnspan=3)
    def check_internet(self):
        try:
            requests.get("https://www.google.com", timeout=3)
            return True
        except:
            return False

    

    # ---------------- LOGIC ----------------
    def convert_currency(self):
        try:
            amount = float(self.amount_entry.get())
            from_curr = self.from_currency.get()
            to_curr = self.to_currency.get()

            rates, source, timestamp = self.get_rates(from_curr)
            converted = amount * rates[to_curr]

            self.result_label.config(
                text=f"{amount:.2f} {from_curr} = {converted:.2f} {to_curr}"
            )

            online = self.check_internet()
            icon = "🟢 Online" if online else "🔴 Offline"

            self.status_label.config(
                text=f"{icon} | {source} | Updated: {timestamp}"
            )

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def get_rates(self, base):
        try:
            url = f"{BASE_URL}/{API_KEY}/latest/{base}"
            data = requests.get(url, timeout=5).json()

            if data.get("result") == "success":
                cache = {
                    "rates": data["conversion_rates"],
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                with open(CACHE_FILE, "w") as f:
                    json.dump(cache, f)
                return cache["rates"], "Online", cache["timestamp"]
        except:
            pass

        if not os.path.exists(CACHE_FILE):
            raise Exception("Offline and no cached data")

        with open(CACHE_FILE, "r") as f:
            cache = json.load(f)

        return cache["rates"], "Offline (cached)", cache.get("timestamp", "Unknown")

    # ---------------- UI HELPERS ----------------
    def swap_currencies(self):
        f = self.from_currency.get()
        t = self.to_currency.get()
        self.from_currency.set(t)
        self.to_currency.set(f)

    def toggle_dark_mode(self):
        self.dark_mode = not self.dark_mode
        self.apply_theme()

    def apply_theme(self):
        bg = "#2b2b2b" if self.dark_mode else "#f0f0f0"
        fg = "white" if self.dark_mode else "black"
        entry_bg = "#3c3f41" if self.dark_mode else "white"

        self.root.configure(bg=bg)
        self.container.configure(bg=bg)

        # tk widgets (safe)
        for lbl in self.tk_labels:
            lbl.configure(bg=bg, fg=fg)

        for btn in self.tk_buttons:
            btn.configure(
                bg=bg,
                fg=fg,
                activebackground=entry_bg,
                activeforeground=fg
            )

        for ent in self.tk_entries:
            ent.configure(
                bg=entry_bg,
                fg=fg,
                insertbackground=fg
            )

        # ttk widgets (style ONLY)
        self.style.configure(
            "TCombobox",
            fieldbackground=entry_bg,
            background=entry_bg,
            foreground=fg
        )


            
        def check_internet(self):
            try:
                requests.get("https://www.google.com", timeout=3)
                return True
            except:
                return False


# ---------------- MAIN ----------------
if __name__ == "__main__":
    root = tk.Tk()
    app = CurrencyConverterApp(root)
    root.mainloop()
