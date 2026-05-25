"""
Smart Expense Tracker — Tkinter GUI
Features: Add/delete expenses, categorize them, view monthly summaries, persist data to JSON.
"""
#Rish

import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime
from collections import defaultdict

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expenses.json")

CATEGORIES = ["Food", "Rent", "Transport", "Shopping", "Fun", "Health", "Utilities", "Other"]

CATEGORY_COLORS = {
    "Food":       "#E76F51",
    "Rent":       "#264653",
    "Transport":  "#2A9D8F",
    "Shopping":   "#8338EC",
    "Fun":        "#F4A261",
    "Health":     "#06D6A0",
    "Utilities":  "#457B9D",
    "Other":      "#6C757D",
}

# ── Data Layer ──────────────────────────────────────────────────────────────

def load_expenses():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []


def save_expenses(expenses):
    with open(DATA_FILE, "w") as f:
        json.dump(expenses, f, indent=2)


# ── Main Application ─────────────────────────────────────────────────────────

class ExpenseTracker(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Smart Expense Tracker")
        self.geometry("900x640")
        self.minsize(760, 540)
        self.configure(bg="#F7F4EF")
        self.resizable(True, True)

        self.expenses = load_expenses()
        self._build_styles()
        self._build_ui()
        self._refresh_list()
        self._refresh_summary()

    # ── Styles ───────────────────────────────────────────────────────────────

    def _build_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("TFrame", background="#F7F4EF")
        style.configure("Card.TFrame", background="#FFFFFF", relief="flat")
        style.configure("TLabel", background="#F7F4EF", font=("Helvetica", 11))
        style.configure("Header.TLabel", background="#1A1A2E", foreground="#FFFFFF",
                        font=("Helvetica", 15, "bold"))
        style.configure("Title.TLabel", background="#F7F4EF",
                        font=("Helvetica", 13, "bold"), foreground="#1A1A2E")
        style.configure("Muted.TLabel", background="#F7F4EF",
                        font=("Helvetica", 10), foreground="#888888")
        style.configure("CardLabel.TLabel", background="#FFFFFF",
                        font=("Helvetica", 11), foreground="#333333")
        style.configure("CardTitle.TLabel", background="#FFFFFF",
                        font=("Helvetica", 12, "bold"), foreground="#1A1A2E")
        style.configure("Big.TLabel", background="#FFFFFF",
                        font=("Helvetica", 22, "bold"), foreground="#1A1A2E")
        style.configure("TCombobox", font=("Helvetica", 11))
        style.configure("TEntry", font=("Helvetica", 11))

        style.configure("Add.TButton",
                        background="#1A1A2E", foreground="#FFFFFF",
                        font=("Helvetica", 11, "bold"),
                        relief="flat", borderwidth=0, padding=(16, 8))
        style.map("Add.TButton",
                  background=[("active", "#2E2E4E"), ("pressed", "#0D0D1A")])

        style.configure("Del.TButton",
                        background="#E76F51", foreground="#FFFFFF",
                        font=("Helvetica", 10), relief="flat", padding=(8, 4))
        style.map("Del.TButton",
                  background=[("active", "#C45A3E")])

        style.configure("Treeview",
                        background="#FFFFFF", fieldbackground="#FFFFFF",
                        rowheight=34, font=("Helvetica", 11),
                        foreground="#333333")
        style.configure("Treeview.Heading",
                        background="#1A1A2E", foreground="#FFFFFF",
                        font=("Helvetica", 11, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", "#E8E4F8")])

    # ── UI Layout ─────────────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Header bar
        header = tk.Frame(self, bg="#1A1A2E", height=56)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="💰  Smart Expense Tracker",
                 bg="#1A1A2E", fg="#FFFFFF",
                 font=("Helvetica", 15, "bold")).pack(side="left", padx=20, pady=12)

        self.total_label = tk.Label(header, text="",
                                    bg="#1A1A2E", fg="#F4A261",
                                    font=("Helvetica", 13, "bold"))
        self.total_label.pack(side="right", padx=24)

        # ── Main body
        body = ttk.Frame(self)
        body.pack(fill="both", expand=True, padx=16, pady=12)
        body.columnconfigure(0, weight=3)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(1, weight=1)

        self._build_form(body)
        self._build_list(body)
        self._build_summary(body)

    def _card(self, parent, title, row, col, rowspan=1, colspan=1, pady=(0, 10)):
        outer = tk.Frame(parent, bg="#FFFFFF", bd=0,
                         highlightthickness=1, highlightbackground="#E8E4F8")
        outer.grid(row=row, column=col, rowspan=rowspan, columnspan=colspan,
                   sticky="nsew", padx=(0, 10) if col == 0 else 0, pady=pady)
        if title:
            tk.Label(outer, text=title, bg="#FFFFFF",
                     font=("Helvetica", 12, "bold"), fg="#1A1A2E"
                     ).pack(anchor="w", padx=16, pady=(12, 4))
        return outer

    def _build_form(self, parent):
        card = self._card(parent, "Add New Expense", row=0, col=0, pady=(0, 10))
        f = tk.Frame(card, bg="#FFFFFF")
        f.pack(fill="x", padx=16, pady=(0, 14))

        # Row 1: Description + Amount
        tk.Label(f, text="Description", bg="#FFFFFF",
                 font=("Helvetica", 10), fg="#888888").grid(row=0, col=0, sticky="w", pady=(4, 2))
        tk.Label(f, text="Amount (₹)", bg="#FFFFFF",
                 font=("Helvetica", 10), fg="#888888").grid(row=0, column=1, sticky="w", padx=(12, 0))

        self.desc_var = tk.StringVar()
        desc_entry = tk.Entry(f, textvariable=self.desc_var,
                              font=("Helvetica", 11), relief="solid", bd=1,
                              highlightthickness=1, highlightcolor="#8338EC",
                              bg="#FAFAFA", fg="#1A1A2E")
        desc_entry.grid(row=1, column=0, sticky="ew", ipady=6)

        self.amount_var = tk.StringVar()
        amt_entry = tk.Entry(f, textvariable=self.amount_var, width=14,
                             font=("Helvetica", 11), relief="solid", bd=1,
                             bg="#FAFAFA", fg="#1A1A2E")
        amt_entry.grid(row=1, column=1, sticky="ew", padx=(12, 0), ipady=6)

        f.columnconfigure(0, weight=3)
        f.columnconfigure(1, weight=1)

        # Row 2: Category + Date
        tk.Label(f, text="Category", bg="#FFFFFF",
                 font=("Helvetica", 10), fg="#888888").grid(row=2, column=0, sticky="w", pady=(10, 2))
        tk.Label(f, text="Date", bg="#FFFFFF",
                 font=("Helvetica", 10), fg="#888888").grid(row=2, column=1, sticky="w", padx=(12, 0))

        self.cat_var = tk.StringVar(value=CATEGORIES[0])
        cat_combo = ttk.Combobox(f, textvariable=self.cat_var,
                                 values=CATEGORIES, state="readonly",
                                 font=("Helvetica", 11))
        cat_combo.grid(row=3, column=0, sticky="ew", ipady=4)

        self.date_var = tk.StringVar(value=datetime.today().strftime("%Y-%m-%d"))
        date_entry = tk.Entry(f, textvariable=self.date_var,
                              font=("Helvetica", 11), relief="solid", bd=1,
                              bg="#FAFAFA", fg="#1A1A2E")
        date_entry.grid(row=3, column=1, sticky="ew", padx=(12, 0), ipady=6)

        # Add button
        btn_frame = tk.Frame(card, bg="#FFFFFF")
        btn_frame.pack(fill="x", padx=16, pady=(0, 14))
        add_btn = tk.Button(btn_frame, text="+ Add Expense",
                            command=self._add_expense,
                            bg="#1A1A2E", fg="#FFFFFF",
                            font=("Helvetica", 11, "bold"),
                            relief="flat", bd=0, cursor="hand2",
                            activebackground="#2E2E4E", activeforeground="#FFFFFF",
                            padx=20, pady=8)
        add_btn.pack(side="right")
        # bind Enter key
        self.bind("<Return>", lambda e: self._add_expense())

    def _build_list(self, parent):
        card = self._card(parent, "Expense Log", row=1, col=0, pady=(0, 0))
        card.pack_propagate(False)

        # Filter bar
        fbar = tk.Frame(card, bg="#FFFFFF")
        fbar.pack(fill="x", padx=16, pady=(0, 8))

        tk.Label(fbar, text="Filter:", bg="#FFFFFF",
                 font=("Helvetica", 10), fg="#888888").pack(side="left")

        self.filter_var = tk.StringVar(value="All")
        filter_combo = ttk.Combobox(fbar, textvariable=self.filter_var,
                                    values=["All"] + CATEGORIES,
                                    state="readonly", width=12,
                                    font=("Helvetica", 10))
        filter_combo.pack(side="left", padx=(6, 0))
        filter_combo.bind("<<ComboboxSelected>>", lambda e: self._refresh_list())

        self.month_var = tk.StringVar(value="All")
        months = ["All"] + sorted({
            e["date"][:7] for e in self.expenses
        }, reverse=True)
        self.month_combo = ttk.Combobox(fbar, textvariable=self.month_var,
                                        values=months, state="readonly", width=10,
                                        font=("Helvetica", 10))
        self.month_combo.pack(side="left", padx=(8, 0))
        self.month_combo.bind("<<ComboboxSelected>>", lambda e: self._refresh_list())

        del_btn = tk.Button(fbar, text="🗑 Delete Selected",
                            command=self._delete_expense,
                            bg="#E76F51", fg="#FFFFFF",
                            font=("Helvetica", 10), relief="flat",
                            cursor="hand2", padx=10, pady=4,
                            activebackground="#C45A3E", activeforeground="#FFFFFF")
        del_btn.pack(side="right")

        # Treeview
        cols = ("date", "description", "category", "amount")
        self.tree = ttk.Treeview(card, columns=cols, show="headings",
                                  selectmode="browse")
        self.tree.heading("date",        text="Date")
        self.tree.heading("description", text="Description")
        self.tree.heading("category",    text="Category")
        self.tree.heading("amount",      text="Amount (₹)")

        self.tree.column("date",        width=100, anchor="center")
        self.tree.column("description", width=200)
        self.tree.column("category",    width=110, anchor="center")
        self.tree.column("amount",      width=110, anchor="e")

        vsb = ttk.Scrollbar(card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)

        self.tree.pack(side="left", fill="both", expand=True, padx=(16, 0), pady=(0, 12))
        vsb.pack(side="right", fill="y", padx=(0, 8), pady=(0, 12))

    def _build_summary(self, parent):
        card = self._card(parent, "Monthly Summary", row=0, col=1, rowspan=2,
                          pady=(0, 0))

        # Month selector for summary
        mbar = tk.Frame(card, bg="#FFFFFF")
        mbar.pack(fill="x", padx=16, pady=(0, 8))
        tk.Label(mbar, text="Month:", bg="#FFFFFF",
                 font=("Helvetica", 10), fg="#888888").pack(side="left")
        self.sum_month_var = tk.StringVar(value=datetime.today().strftime("%Y-%m"))
        self.sum_month_combo = ttk.Combobox(mbar, textvariable=self.sum_month_var,
                                             values=self._get_months(),
                                             state="readonly", width=10,
                                             font=("Helvetica", 10))
        self.sum_month_combo.pack(side="left", padx=(6, 0))
        self.sum_month_combo.bind("<<ComboboxSelected>>", lambda e: self._refresh_summary())

        # Total card
        total_frame = tk.Frame(card, bg="#1A1A2E", bd=0)
        total_frame.pack(fill="x", padx=16, pady=(0, 12))
        tk.Label(total_frame, text="Total Spent",
                 bg="#1A1A2E", fg="#AAAACC",
                 font=("Helvetica", 10)).pack(anchor="w", padx=12, pady=(10, 0))
        self.summary_total = tk.Label(total_frame, text="₹0",
                                       bg="#1A1A2E", fg="#F4A261",
                                       font=("Helvetica", 24, "bold"))
        self.summary_total.pack(anchor="w", padx=12, pady=(0, 10))

        # Per-category breakdown
        tk.Label(card, text="By Category",
                 bg="#FFFFFF", fg="#888888",
                 font=("Helvetica", 10)).pack(anchor="w", padx=16, pady=(0, 4))

        self.summary_frame = tk.Frame(card, bg="#FFFFFF")
        self.summary_frame.pack(fill="both", expand=True, padx=16, pady=(0, 16))

    # ── Logic ─────────────────────────────────────────────────────────────────

    def _add_expense(self):
        desc   = self.desc_var.get().strip()
        amount = self.amount_var.get().strip()
        cat    = self.cat_var.get()
        date   = self.date_var.get().strip()

        if not desc:
            messagebox.showwarning("Missing Info", "Please enter a description.")
            return
        try:
            amount_f = float(amount)
            if amount_f <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Invalid Amount", "Please enter a valid positive number.")
            return
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            messagebox.showwarning("Invalid Date", "Date must be in YYYY-MM-DD format.")
            return

        expense = {
            "id":          len(self.expenses) + 1,
            "description": desc,
            "amount":      round(amount_f, 2),
            "category":    cat,
            "date":        date,
        }
        self.expenses.append(expense)
        save_expenses(self.expenses)

        self.desc_var.set("")
        self.amount_var.set("")
        self._refresh_month_combos()
        self._refresh_list()
        self._refresh_summary()

    def _delete_expense(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Nothing Selected", "Select a row to delete.")
            return
        iid = selected[0]
        expense_id = int(self.tree.item(iid, "values")[4])   # hidden id column
        self.expenses = [e for e in self.expenses if e["id"] != expense_id]
        save_expenses(self.expenses)
        self._refresh_month_combos()
        self._refresh_list()
        self._refresh_summary()

    def _filtered_expenses(self):
        cat_filter   = self.filter_var.get()
        month_filter = self.month_var.get()
        result = self.expenses
        if cat_filter != "All":
            result = [e for e in result if e["category"] == cat_filter]
        if month_filter != "All":
            result = [e for e in result if e["date"].startswith(month_filter)]
        return sorted(result, key=lambda e: e["date"], reverse=True)

    def _refresh_list(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        # Ensure "amount" column is last, add hidden id
        if "id" not in self.tree["columns"]:
            self.tree["columns"] = ("date", "description", "category", "amount", "id")
            self.tree.column("id", width=0, stretch=False)
            self.tree.heading("id", text="")

        for e in self._filtered_expenses():
            tag = e["category"].lower().replace(" ", "_")
            self.tree.insert("", "end",
                             values=(e["date"], e["description"],
                                     e["category"], f"₹{e['amount']:,.2f}", e["id"]),
                             tags=(tag,))

        # Color-tag rows by category
        for cat, color in CATEGORY_COLORS.items():
            tag = cat.lower().replace(" ", "_")
            # Light version of category color for row bg
            self.tree.tag_configure(tag, foreground=color)

        self._update_total_label()

    def _refresh_summary(self):
        month = self.sum_month_var.get()
        filtered = [e for e in self.expenses if e["date"].startswith(month)]

        total = sum(e["amount"] for e in filtered)
        self.summary_total.config(text=f"₹{total:,.2f}")

        # Clear old rows
        for w in self.summary_frame.winfo_children():
            w.destroy()

        by_cat = defaultdict(float)
        for e in filtered:
            by_cat[e["category"]] += e["amount"]

        if not by_cat:
            tk.Label(self.summary_frame, text="No expenses this month.",
                     bg="#FFFFFF", fg="#AAAAAA",
                     font=("Helvetica", 10)).pack(pady=20)
            return

        for cat in CATEGORIES:
            amt = by_cat.get(cat, 0)
            if amt == 0:
                continue
            row = tk.Frame(self.summary_frame, bg="#FFFFFF")
            row.pack(fill="x", pady=3)

            dot_color = CATEGORY_COLORS.get(cat, "#888888")
            dot = tk.Label(row, text="●", bg="#FFFFFF",
                           fg=dot_color, font=("Helvetica", 10))
            dot.pack(side="left")

            tk.Label(row, text=cat, bg="#FFFFFF",
                     font=("Helvetica", 11), fg="#333333",
                     width=11, anchor="w").pack(side="left", padx=(4, 0))

            # Mini bar
            pct = amt / total if total else 0
            bar_bg = tk.Frame(row, bg="#F0EEF8", height=8, width=80)
            bar_bg.pack(side="left", padx=8)
            bar_bg.pack_propagate(False)
            bar_fill = tk.Frame(bar_bg, bg=dot_color,
                                height=8, width=max(4, int(80 * pct)))
            bar_fill.place(x=0, y=0)

            tk.Label(row, text=f"₹{amt:,.0f}", bg="#FFFFFF",
                     font=("Helvetica", 10, "bold"), fg="#1A1A2E").pack(side="right")

    def _update_total_label(self):
        cat_f   = self.filter_var.get()
        month_f = self.month_var.get()
        total   = sum(e["amount"] for e in self._filtered_expenses())
        label   = f"Total: ₹{total:,.2f}"
        if cat_f != "All":
            label += f"  [{cat_f}]"
        if month_f != "All":
            label += f"  [{month_f}]"
        self.total_label.config(text=label)

    def _get_months(self):
        months = sorted({e["date"][:7] for e in self.expenses}, reverse=True)
        if not months:
            months = [datetime.today().strftime("%Y-%m")]
        return months

    def _refresh_month_combos(self):
        months = self._get_months()
        self.sum_month_combo["values"] = months
        self.month_combo["values"] = ["All"] + months


# ── Entry Point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = ExpenseTracker()
    app.mainloop()
