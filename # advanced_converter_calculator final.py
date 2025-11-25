# advanced_converter_calculator.py
import tkinter as tk
from tkinter import ttk, messagebox
import requests
import math
import threading

# ----------------------
# Helper: Currency API
# ----------------------
API_URL = "https://api.exchangerate.host/convert"

# A small fallback table if API is unreachable (rates as demo placeholders)
FALLBACK_RATES = {
    ("INR", "USD"): 0.012,
    ("USD", "INR"): 83.20,
    ("INR", "EUR"): 0.011,
    ("EUR", "INR"): 90.50,
    ("USD", "EUR"): 0.92,
    ("EUR", "USD"): 1.09
}

def fetch_conversion(from_cc, to_cc, amount):
    """
    Try live conversion using exchangerate.host; if fails, use fallback rates.
    Returns (success_bool, converted_value_or_error_message, source_text)
    """
    try:
        params = {"from": from_cc, "to": to_cc, "amount": amount}
        resp = requests.get(API_URL, params=params, timeout=6)
        resp.raise_for_status()
        data = resp.json()
        if data.get("success", True) is False:
            return False, "API returned error", "live"
        result = data.get("result")
        if result is None:
            return False, "No result in API response", "live"
        return True, float(result), "live"
    except Exception as e:
        # use fallback if available
        key = (from_cc.upper(), to_cc.upper())
        if key in FALLBACK_RATES:
            try:
                rate = FALLBACK_RATES[key]
                return True, round(amount * rate, 6), "fallback"
            except Exception:
                return False, f"Fallback error: {e}", "fallback"
        return False, f"Network/API error: {e}", "error"

# ----------------------
# GUI App
# ----------------------
class AdvancedApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Advanced Converter + Scientific Calculator")
        self.geometry("760x640")   # medium screen widesize
        self.resizable(False, False)
        self.style = ttk.Style()
        self.theme_is_dark = False

        # set up styles for rounded-ish buttons using padding & colors
        self.style.theme_use("clam")
        self.style.configure("Rounded.TButton",
                             font=("Segoe UI", 11, "bold"),
                             padding=8)
        self.style.map("Rounded.TButton",
                       background=[("active", "#2b6fb3")])

        # Notebook
        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=10, pady=10)

        # Tabs
        self.create_converters_tab()
        self.create_scientific_tab()
        self.create_misc_tab()

        # Topbar: Theme toggle
        topbar = ttk.Frame(self)
        topbar.pack(fill="x", padx=10)
        ttk.Button(topbar, text="Toggle Theme", style="Rounded.TButton", command=self.toggle_theme).pack(side="right")
        self.apply_light_theme()

    # ----------------------
    # Converters Tab
    # ----------------------
    def create_converters_tab(self):
        tab = ttk.Frame(self.nb)
        self.nb.add(tab, text="Converters")

        left = ttk.Frame(tab)
        left.pack(side="left", fill="both", expand=True, padx=8, pady=8)

        right = ttk.Frame(tab, width=320)
        right.pack(side="right", fill="y", padx=8, pady=8)

        # Currency Converter (Live)
        cur_frame = ttk.LabelFrame(left, text="Currency Converter (Live API)")
        cur_frame.pack(fill="x", pady=6)

        row = ttk.Frame(cur_frame); row.pack(fill="x", pady=4)
        ttk.Label(row, text="Amount:").pack(side="left")
        self.cur_amount = ttk.Entry(row, width=12); self.cur_amount.pack(side="left", padx=6)
        ttk.Label(row, text="From:").pack(side="left", padx=(12,0))
        self.cur_from = ttk.Combobox(row, values=["INR","USD","EUR","GBP","JPY"], width=6); self.cur_from.pack(side="left", padx=4); self.cur_from.set("INR")
        ttk.Label(row, text="To:").pack(side="left", padx=(8,0))
        self.cur_to = ttk.Combobox(row, values=["USD","INR","EUR","GBP","JPY"], width=6); self.cur_to.pack(side="left", padx=4); self.cur_to.set("USD")

        btn_row = ttk.Frame(cur_frame); btn_row.pack(fill="x", pady=6)
        ttk.Button(btn_row, text="Convert (Live)", style="Rounded.TButton", command=self.convert_currency_live).pack(side="left")
        ttk.Button(btn_row, text="Convert (Offline)", style="Rounded.TButton", command=self.convert_currency_offline).pack(side="left", padx=8)

        self.cur_result = ttk.Label(cur_frame, text="Result: -", font=("Segoe UI", 11))
        self.cur_result.pack(anchor="w", pady=4)

        self.cur_status = ttk.Label(cur_frame, text="Status: Idle", font=("Segoe UI", 9))
        self.cur_status.pack(anchor="w")

        # Length Converter
        len_frame = ttk.LabelFrame(left, text="Length Converter")
        len_frame.pack(fill="x", pady=6)
        lr = ttk.Frame(len_frame); lr.pack(fill="x")
        ttk.Label(lr, text="Value:").pack(side="left")
        self.len_val = ttk.Entry(lr, width=10); self.len_val.pack(side="left", padx=6)
        self.len_choice = ttk.Combobox(lr, values=["Meters to Kilometers","Kilometers to Meters","Centimeters to Meters","Meters to Centimeters"], width=24)
        self.len_choice.pack(side="left", padx=8); self.len_choice.current(0)
        ttk.Button(len_frame, text="Convert", style="Rounded.TButton", command=self.convert_length).pack(pady=6)
        self.len_result = ttk.Label(len_frame, text="Result: -"); self.len_result.pack()

        # Weight Converter
        wt_frame = ttk.LabelFrame(left, text="Weight Converter")
        wt_frame.pack(fill="x", pady=6)
        wr = ttk.Frame(wt_frame); wr.pack(fill="x")
        ttk.Label(wr, text="Value:").pack(side="left")
        self.wt_val = ttk.Entry(wr, width=10); self.wt_val.pack(side="left", padx=6)
        self.wt_choice = ttk.Combobox(wr, values=["Kg to Grams","Grams to Kg","Kg to Pounds","Pounds to Kg"], width=24)
        self.wt_choice.pack(side="left", padx=8); self.wt_choice.current(0)
        ttk.Button(wt_frame, text="Convert", style="Rounded.TButton", command=self.convert_weight).pack(pady=6)
        self.wt_result = ttk.Label(wt_frame, text="Result: -"); self.wt_result.pack()

        # Temperature Converter
        tmp_frame = ttk.LabelFrame(left, text="Temperature Converter")
        tmp_frame.pack(fill="x", pady=6)
        tr = ttk.Frame(tmp_frame); tr.pack(fill="x")
        ttk.Label(tr, text="Value:").pack(side="left")
        self.tmp_val = ttk.Entry(tr, width=10); self.tmp_val.pack(side="left", padx=6)
        self.tmp_choice = ttk.Combobox(tr, values=["C to F","F to C","C to K","K to C"], width=16)
        self.tmp_choice.pack(side="left", padx=8); self.tmp_choice.current(0)
        ttk.Button(tmp_frame, text="Convert", style="Rounded.TButton", command=self.convert_temp).pack(pady=6)
        self.tmp_result = ttk.Label(tmp_frame, text="Result: -"); self.tmp_result.pack()

        # Right side: quick notes + live info
        ttk.Label(right, text="Notes", font=("Segoe UI", 11, "bold")).pack(anchor="nw")
        notes = ("• Currency uses exchangerate.host API (live) when online.\n"
                 "• Offline fallback rates used if network fails.\n"
                 "• Scientific calculator in separate tab uses radians for trig.")
        ttk.Label(right, text=notes, wraplength=280).pack(anchor="nw", pady=6)

        self.live_info = ttk.Label(right, text="Latest conversion: -")
        self.live_info.pack(anchor="nw", pady=6)

    # ----------------------
    # Scientific Tab
    # ----------------------
    def create_scientific_tab(self):
        tab = ttk.Frame(self.nb)
        self.nb.add(tab, text="Scientific Calculator")

        self.sc_display_var = tk.StringVar()
        sc_display = ttk.Entry(tab, textvariable=self.sc_display_var, font=("Consolas", 20), justify="right")
        sc_display.pack(fill="x", padx=10, pady=10)

        # Buttons layout
        rows = [
            ["7","8","9","/","sin"],
            ["4","5","6","*","cos"],
            ["1","2","3","-","tan"],
            ["0",".","^","+","-"],
            ["("," )","sqrt","log","ln"],
            ["pi","e","fact","Ans","="],
            ["C", "AC"],   # Clear buttons added here

        ]
        btn_frame = ttk.Frame(tab)
        btn_frame.pack(fill="both", expand=True, padx=8, pady=8)

        for r, row in enumerate(rows):
            rf = ttk.Frame(btn_frame)
            rf.pack(fill="x", expand=True)
            for key in row:
                ttk.Button(rf, text=key, style="Rounded.TButton", command=lambda k=key: self.sc_button_click(k)).pack(side="left", expand=True, fill="x", padx=3, pady=3)

        # history for calculator results
        self.sc_history = []
        self.sc_hist_box = tk.Listbox(tab, height=6)
        self.sc_hist_box.pack(fill="x", padx=10)
        self.sc_hist_box.bind("<Double-Button-1>", self.sc_use_history)

    # ----------------------
    # Misc Tab (empty placeholder or extra features)
    # ----------------------
    def create_misc_tab(self):
        tab = ttk.Frame(self.nb)
        self.nb.add(tab, text="Extras")
        ttk.Label(tab, text="Extras & Settings (placeholder)").pack(pady=20)

    # ----------------------
    # Conversion handlers
    # ----------------------
    def set_status(self, text):
        try:
            self.cur_status.config(text=f"Status: {text}")
        except:
            pass

    def convert_currency_live(self):
        try:
            amount = float(self.cur_amount.get())
        except:
            messagebox.showerror("Input error", "Enter a valid number for amount.")
            return
        frm = self.cur_from.get().strip().upper()
        to = self.cur_to.get().strip().upper()
        self.set_status("Fetching live rate...")
        # Run network in thread so UI doesn't freeze
        def worker():
            ok, val, source = fetch_conversion(frm, to, amount)
            if ok:
                self.cur_result.config(text=f"Result: {val:.4f} {to}")
                self.set_status(f"Done (source: {source})")
                self.live_info.config(text=f"Last: {amount} {frm} → {val:.4f} {to} ({source})")
            else:
                self.cur_result.config(text=f"Error: {val}")
                self.set_status("Error")
        threading.Thread(target=worker, daemon=True).start()

    def convert_currency_offline(self):
        try:
            amount = float(self.cur_amount.get())
        except:
            messagebox.showerror("Input error", "Enter a valid number for amount.")
            return
        frm = self.cur_from.get().strip().upper()
        to = self.cur_to.get().strip().upper()
        key = (frm, to)
        if key in FALLBACK_RATES:
            val = amount * FALLBACK_RATES[key]
            self.cur_result.config(text=f"Result (offline): {val:.4f} {to}")
            self.set_status("Offline conversion used")
        else:
            messagebox.showinfo("No offline rate", "No offline rate available for this pair. Try live convert.")

    def convert_length(self):
        try:
            v = float(self.len_val.get())
        except:
            messagebox.showerror("Input error", "Enter a valid number.")
            return
        choice = self.len_choice.get()
        if choice == "Meters to Kilometers":
            res = v / 1000
        elif choice == "Kilometers to Meters":
            res = v * 1000
        elif choice == "Centimeters to Meters":
            res = v / 100
        else:
            res = v * 100
        self.len_result.config(text=f"Result: {res:.6g}")

    def convert_weight(self):
        try:
            v = float(self.wt_val.get())
        except:
            messagebox.showerror("Input error", "Enter a valid number.")
            return
        choice = self.wt_choice.get()
        if choice == "Kg to Grams":
            res = v * 1000
        elif choice == "Grams to Kg":
            res = v / 1000
        elif choice == "Kg to Pounds":
            res = v * 2.205
        else:
            res = v / 2.205
        self.wt_result.config(text=f"Result: {res:.6g}")

    def convert_temp(self):
        try:
            v = float(self.tmp_val.get())
        except:
            messagebox.showerror("Input error", "Enter a valid number.")
            return
        choice = self.tmp_choice.get()
        if choice == "C to F":
            res = (v * 9/5) + 32
        elif choice == "F to C":
            res = (v - 32) * 5/9
        elif choice == "C to K":
            res = v + 273.15
        else:
            res = v - 273.15
        self.tmp_result.config(text=f"Result: {res:.4f}")

    # ----------------------
    # Scientific calculator handlers
    # ----------------------
    def sc_button_click(self, key):
        cur = self.sc_display_var.get()
        if key == "=":
            self.sc_evaluate()
            return
        if key == "C":
            self.sc_display_var.set("")
            return
        if key == "Ans":
            if self.sc_history:
                self.sc_display_var.set(cur + str(self.sc_history[-1]))
            return
        if key == "pi":
            self.sc_display_var.set(cur + str(math.pi))
            return
        if key == "e":
            self.sc_display_var.set(cur + str(math.e))
            return
        if key == "fact":
            self.sc_display_var.set(cur + "math.factorial(")
            return
        if key in ("sin","cos","tan","sqrt","log","ln"):
            if key == "ln":
                self.sc_display_var.set(cur + "math.log(")
            elif key == "log":
                self.sc_display_var.set(cur + "math.log10(")
            elif key == "sqrt":
                self.sc_display_var.set(cur + "math.sqrt(")
            else:
                self.sc_display_var.set(cur + f"math.{key}(")
            return
        if key == "^":
            self.sc_display_var.set(cur + "**")
            return
        # default: append
        self.sc_display_var.set(cur + key)

    def sc_evaluate(self):
        expr = self.sc_display_var.get().strip()
        if not expr:
            return
        try:
            # Evaluate safely with math namespace only
            allowed = {"math": math, "__builtins__": {}}
            res = eval(expr, allowed, {})
            # format result
            if isinstance(res, float):
                res = round(res, 10)
                if res.is_integer():
                    res = int(res)
            self.sc_history.append(res)
            self.sc_hist_box.insert(0, f"{expr} = {res}")
            self.sc_display_var.set(str(res))
        except Exception as e:
            messagebox.showerror("Calc error", f"Invalid expression:\n{e}")
            self.sc_display_var.set("")

    def sc_use_history(self, event):
        try:
            sel = self.sc_hist_box.get(self.sc_hist_box.curselection())
            expr = sel.split(" = ")[0]
            self.sc_display_var.set(expr)
        except:
            pass

    # ----------------------
    # Theme toggle
    # ----------------------
    def apply_light_theme(self):
        self.configure(bg="#f0f4f8")
        self.style.configure("TLabel", background="#f0f4f8", foreground="#000")
        self.style.configure("TFrame", background="#f0f4f8")
        self.style.configure("Rounded.TButton", background="#3A8DFF", foreground="#fff")
        self.style.configure("TEntry", fieldbackground="#ffffff", background="#ffffff")
        self.theme_is_dark = False

    def apply_dark_theme(self):
        self.configure(bg="#121212")
        self.style.configure("TLabel", background="#121212", foreground="#eee")
        self.style.configure("TFrame", background="#121212")
        self.style.configure("Rounded.TButton", background="#2b6fb3", foreground="#fff")
        self.style.configure("TEntry", fieldbackground="#2a2a2a", background="#2a2a2a", foreground="#fff")
        self.theme_is_dark = True

    def toggle_theme(self):
        if self.theme_is_dark:
            self.apply_light_theme()
        else:
            self.apply_dark_theme()

# ----------------------
# Run the app
# ----------------------
if __name__ == "__main__":
    app = AdvancedApp()
    app.mainloop()
