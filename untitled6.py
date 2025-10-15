import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime

class SupermarketApp:
    # ————— البيانات الثابتة (الأسعار) —————
    PRICES_BOQ = {
        "رز": 1.5, "عدس": 2, "حمص": 1.8, "فول": 1.6, "برغل": 1.7, "فاصوليا": 2.2,
        "شعير": 1.4, "لوبيا": 1.9, "قمح": 1.3, "ذرة": 1.8, "سمسم": 3,
        "كزبرة": 1.2, "كمون": 1.5, "فلفل اسود": 2.5, "ملح": 0.5, "شوفان": 2.1,
        "بازلاء": 2.4, "حبوب مشكلة": 2.8
    }

    PRICES_ELEC = {
        "مصباح": 5, "سلك كهرباء": 2.5, "مفتاح كهرباء": 1.5, "فيشة": 1.2, "شاحن": 4,
        "بطارية": 3, "مروحة": 20, "مدفأة": 50, "غلاية": 15, "مكواة": 18, "مايكرويف": 120,
        "ثلاجة": 300, "غسالة": 250, "تلفاز": 400, "كومبيوتر": 500, "لابتوب": 600,
        "راوتر": 25, "كاميرا": 150
    }

    PRICES_HOME = {
        "صابون": 1, "شامبو": 2.5, "مسحوق غسيل": 3, "ممسحة": 4, "سطل": 2,
        "كيس قمامة": 0.5, "مطره": 1.5, "مناديل": 1.2, "أكواب": 2, "صحون": 3,
        "ملاعق": 1.5, "شوَك": 1.5, "سكاكين": 2, "سجادة": 20, "مفرش": 10,
        "مخدة": 5, "بطانية": 15, "ستارة": 8
    }

    AR_DAYS = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]

    def __init__(self, root):
        self.root = root
        self.root.title("سوبر ماركت  - نظام الفوترة")
        # درجتين كحلي=========================
        self.COLOR_DARK = "#001836"
        self.COLOR_LIGHT = "#002a55"
        self.root.configure(bg=self.COLOR_LIGHT)
        self.root.geometry("1450x820")

        # رقم الفاتورة (صيغة 999/<رقم>)==============
        self.invoice_prefix = "999"
        self.invoice_seq = 10000  # 
        self.buyer_name = "*****"

        # قواميس مدخلات الكميات (StringVar حتى تبقى فاضية بالبداية)==============
        self.entries_boq = {}
        self.entries_elec = {}
        self.entries_home = {}

        # إعداد فلتر الأرقام فقط==================
        self.vcmd = (self.root.register(self.validate_number), "%P")

        # ——— الواجهة ———===============
        self.build_header()
        self.build_body()
        self.build_footer()

        # أول تحديث للفاتورة========================
        self.update_invoice_preview()

    # —————— التحقق: أرقام فقط ——————======================
    def validate_number(self, proposed: str) -> bool:
        # يسمح فارغ أو أرقام فقط===============
        return proposed.isdigit() or proposed == ""

    # —————— الترويسة ——————===============
    def build_header(self):
        header = tk.Frame(self.root, bg=self.COLOR_DARK, height=80)
        header.pack(side="top", fill="x")

        title = tk.Label(
            header,
            text="سوبر ماركت ",
            bg=self.COLOR_DARK, fg="white",
            font=("Arabic Typesetting", 28, "bold")
        )
        title.pack(side="left", padx=20)

        tagline = tk.Label(
            header,
            text=" : معكم دائمًا بأفضل الأسعار والخدمة ",
            bg=self.COLOR_DARK, fg="white",
            font=("Arial", 14)
        )
        tagline.pack(side="right", padx=20)

    # —————— الجسم ——————============================
    def build_body(self):
        body = tk.Frame(self.root, bg=self.COLOR_LIGHT)
        body.pack(side="top", fill="both", expand=True, padx=10, pady=10)

        # أعمدة المنتجات (3 أقسام=====================)
        left_cols = tk.Frame(body, bg=self.COLOR_LIGHT)
        left_cols.pack(side="left", fill="both", expand=True)

        self.build_section(left_cols, "البقوليات", self.PRICES_BOQ, self.entries_boq)
        self.build_section(left_cols, "الكهرباء", self.PRICES_ELEC, self.entries_elec)
        self.build_section(left_cols, "لوازم البيت", self.PRICES_HOME, self.entries_home)

        # عمود الفاتورة على اليمين==========================
        invoice_panel = tk.Frame(body, bg=self.COLOR_LIGHT, width=420)
        invoice_panel.pack(side="right", fill="y")
        invoice_panel.pack_propagate(False)

        # معلومات أعلى لوحة الفاتورة + أزرار عامة=================
        top_controls = tk.Frame(invoice_panel, bg=self.COLOR_LIGHT)
        top_controls.pack(fill="x", pady=(0, 8))

        # أزرار===============================
        btn_issue = tk.Button(
            top_controls, text="إصدار الفاتورة", command=self.generate_invoice,
            bg="#1f9d55", fg="white", width=14
        )
        btn_issue.pack(side="right", padx=4)

        btn_calc = tk.Button(
            top_controls, text="الحساب", command=self.show_totals_popup,
            bg="#f59e0b", fg="white", width=10
        )
        btn_calc.pack(side="right", padx=4)

        btn_clear = tk.Button(
            top_controls, text="إفراغ السطر", command=self.clear_entries,
            bg="#2563eb", fg="white", width=10
        )
        btn_clear.pack(side="right", padx=4)

        btn_prices = tk.Button(
            top_controls, text="عرض أسعار المنتجات", command=self.show_prices_window,
            bg="#6b7280", fg="white", width=16
        )
        btn_prices.pack(side="left", padx=4)

        btn_exit = tk.Button(
            top_controls, text="إغلاق", command=self.root.destroy,
            bg="#ef4444", fg="white", width=8
        )
        btn_exit.pack(side="left", padx=4)

        # صندوق الفاتورة=====================
        invoice_box_frame = tk.Frame(invoice_panel, bg=self.COLOR_LIGHT)
        invoice_box_frame.pack(fill="both", expand=True)

        self.invoice_box = tk.Text(
            invoice_box_frame, width=50, font=("Consolas", 12),
            bg=self.COLOR_DARK, fg="yellow"
        )
        self.invoice_box.pack(fill="both", expand=True)
        self.invoice_box.config(state="disabled")

    # —————— قسم منتجات ——————========================
    def build_section(self, parent, title, price_dict, entries_dict):
        sec = tk.LabelFrame(
            parent, text=title, bg=self.COLOR_LIGHT, fg="white",
            font=("Arial", 14, "bold"), bd=2, relief="groove", labelanchor="n"
        )
        sec.pack(side="left", fill="both", expand=True, padx=6)

        # شبكة مرتبة (اسم الصنف + إدخال كمية)===============
        inner = tk.Frame(sec, bg=self.COLOR_LIGHT)
        inner.pack(fill="both", expand=True, padx=8, pady=8)

        # لا نعرض الأسعار هنا (حسب طلبك)، فقط أسماء + كميات==================
        for i, item in enumerate(price_dict.keys()):
            row = tk.Frame(inner, bg=self.COLOR_LIGHT)
            row.grid(row=i, column=0, sticky="ew", pady=2)
            row.grid_columnconfigure(0, weight=1)

            lbl = tk.Label(row, text=item, bg=self.COLOR_LIGHT, fg="white", anchor="w")
            lbl.pack(side="left", fill="x", expand=True)

            var = tk.StringVar(value="")  # فارغ بالبداية
            ent = tk.Entry(
                row, textvariable=var, width=6, justify="center",
                validate="key", validatecommand=self.vcmd
            )
            ent.pack(side="right")
            # أي تغيير يحدث معاينة الفاتورة مباشرة==================
            var.trace_add("write", lambda *args: self.update_invoice_preview())

            entries_dict[item] = var

    # —————— تجميع الحسابات ——————=======================
    def get_totals(self):
        def sum_section(prices, entries):
            total = 0.0
            for item, var in entries.items():
                qty = int(var.get()) if var.get().isdigit() and var.get() != "" else 0
                total += prices[item] * qty
            return round(total, 2)

        total_boq = sum_section(self.PRICES_BOQ, self.entries_boq)
        total_elec = sum_section(self.PRICES_ELEC, self.entries_elec)
        total_home = sum_section(self.PRICES_HOME, self.entries_home)
        total_all = round(total_boq + total_elec + total_home, 2)
        return total_boq, total_elec, total_home, total_all

    # —————— تحديث معاينة الفاتورة ——————=========================
    def update_invoice_preview(self):
        self.invoice_box.config(state="normal")
        self.invoice_box.delete("1.0", tk.END)

        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%H:%M:%S")
        day_ar = self.AR_DAYS[now.weekday()]  # يوم عربي

        inv_code = f"{self.invoice_prefix}/{self.invoice_seq}"
        header = (
            "أهلا وسهلا بكم\n"
            f"رقم الفاتورة: {inv_code}\n"
            f"اسم المشتري: {self.buyer_name}\n"
            f"اليوم: {day_ar}   التاريخ: {date_str}   الوقت: {time_str}\n"
            "----------------------------------------\n"
        )
        self.invoice_box.insert(tk.END, header)

        # تفاصيل الأصناف المختارة فقط=================
        for group_prices, group_entries in [
            (self.PRICES_BOQ, self.entries_boq),
            (self.PRICES_ELEC, self.entries_elec),
            (self.PRICES_HOME, self.entries_home),
        ]:
            for item, var in group_entries.items():
                qty = int(var.get()) if var.get().isdigit() and var.get() != "" else 0
                if qty > 0:
                    price = group_prices[item] * qty
                    self.invoice_box.insert(tk.END, f"{item} x {qty} = {round(price, 2)} JD\n")

        self.invoice_box.insert(tk.END, "----------------------------------------\n")
        total_boq, total_elec, total_home, total_all = self.get_totals()
        self.invoice_box.insert(tk.END, f"إجمالي البقوليات : {total_boq} JD\n")
        self.invoice_box.insert(tk.END, f"إجمالي الكهرباء   : {total_elec} JD\n")
        self.invoice_box.insert(tk.END, f"إجمالي لوازم البيت: {total_home} JD\n")
        self.invoice_box.insert(tk.END, "----------------------------------------\n")
        self.invoice_box.insert(tk.END, f"المجموع الكلي: {total_all} JD\n")

        self.invoice_box.config(state="disabled")

    # —————— نافذة الأسعار ——————=======================
    def show_prices_window(self):
        win = tk.Toplevel(self.root)
        win.title("أسعار المنتجات")
        win.configure(bg=self.COLOR_LIGHT)
        win.geometry("700x600")

        title = tk.Label(win, text="قائمة الأسعار", bg=self.COLOR_DARK, fg="white",
                         font=("Arial", 16, "bold"))
        title.pack(fill="x")

        container = tk.Frame(win, bg=self.COLOR_LIGHT)
        container.pack(fill="both", expand=True, padx=10, pady=10)

        # شجرة أسعار لكل قسم========================
        def add_tree(parent, heading, data):
            lf = tk.LabelFrame(parent, text=heading, bg=self.COLOR_LIGHT, fg="white",
                               font=("Arial", 12, "bold"))
            lf.pack(fill="both", expand=True, padx=6, pady=6)
            tree = ttk.Treeview(lf, columns=("price",), show="headings", height=6)
            tree.heading("price", text="السعر (JD)")
            tree.column("price", anchor="center", width=120)
            # عمود الاسم===========================
            tree["displaycolumns"] = ("price",)
            tree.pack(fill="both", expand=True, padx=6, pady=6)

            # حيلة لعرض الاسم كـ #0 (نضيفه في text ونفعل show=tree headings + #0)===================
            tree.configure(show=("tree", "headings"))
            tree.heading("#0", text="الصنف")
            tree.column("#0", anchor="w")

            for item, price in data.items():
                tree.insert("", "end", text=item, values=(price,))

        style = ttk.Style(win)
        style.theme_use("default")
        style.configure("Treeview", background="white", foreground="black", rowheight=24, fieldbackground="white")
        style.map("Treeview", background=[("selected", "#cbd5e1")])

        add_tree(container, "البقوليات", self.PRICES_BOQ)
        add_tree(container, "الكهرباء", self.PRICES_ELEC)
        add_tree(container, "لوازم البيت", self.PRICES_HOME)

        btn_back = tk.Button(win, text="رجوع", command=win.destroy, bg="#6b7280", fg="white", width=10)
        btn_back.pack(pady=6)

    # —————— عرض الإجماليات ——————=======================
    def show_totals_popup(self):
        total_boq, total_elec, total_home, total_all = self.get_totals()
        messagebox.showinfo(
            "الإجماليات",
            f"إجمالي البقوليات : {total_boq} JD\n"
            f"إجمالي الكهرباء   : {total_elec} JD\n"
            f"إجمالي لوازم البيت: {total_home} JD\n"
            "----------------------------\n"
            f"المجموع الكلي: {total_all} JD"
        )

    # —————— إصدار الفاتورة (حفظ TXT) ——————======================
    def generate_invoice(self):
        inv_code = f"{self.invoice_prefix}-{self.invoice_seq}"
        filename = f"فاتورة_{inv_code}.txt"
        content = self.invoice_box.get("1.0", tk.END)
        try:
            with open(filename, "w", encoding="utf-8") as f:
                f.write(content)
            messagebox.showinfo("تم الحفظ", f"تم حفظ الفاتورة باسم:\n{filename}")
            # زيادة رقم الفاتورة للتالية===================
            self.invoice_seq += 1
            self.update_invoice_preview()
        except Exception as e:
            messagebox.showerror("خطأ", f"تعذر حفظ الفاتورة:\n{e}")

    # —————— إفراغ السطور ——————================
    def clear_entries(self):
        for group in (self.entries_boq, self.entries_elec, self.entries_home):
            for var in group.values():
                var.set("")
        self.update_invoice_preview()

    # —————— الفوتر ——————========================
    def build_footer(self):
        footer = tk.Frame(self.root, bg=self.COLOR_DARK, height=40)
        footer.pack(side="bottom", fill="x")
        tk.Label(
            footer,
            text="سوبر ماركت— شكراً لتسوقكم معنا ️",
            bg=self.COLOR_DARK, fg="white",
            font=("Arial", 12)
        ).pack(pady=6)

if __name__ == "__main__":
    root = tk.Tk()
    app = SupermarketApp(root)
    root.mainloop()
