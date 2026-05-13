import tkinter as tk
from tkinter import ttk, messagebox

from datetime import date, datetime
import json

class CashierApp:
    def __init__(self, root):
        self.root = root
        self.root.title("نظام الكاشير - متجر")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # تهيئة البيانات المحلية
        self.init_local_data()
        
        # متغيرات
        self.current_invoice_items = []
        self.total_amount = 0.0
        
        self.setup_ui()
    
    def init_local_data(self):
        """تهيئة البيانات المحلية بدلاً من قاعدة البيانات"""
        self.products = []
        self.invoices = []
        self.invoice_items = []
        self.expenses = []
        self.daily_cash = {}
        self.product_id_counter = 1
        self.invoice_id_counter = 1
        self.expense_id_counter = 1
        
        # إضافة بعض المنتجات التجريبية
        self.add_sample_products()
    
    def add_sample_products(self):
        """إضافة منتجات تجريبية"""
        sample_products = [
            {'name': 'الأرز', 'price': 15.0, 'stock': 50},
            {'name': 'الزيت', 'price': 25.0, 'stock': 30},
            {'name': 'السكر', 'price': 10.0, 'stock': 40},
            {'name': 'الشاي', 'price': 20.0, 'stock': 25},
            {'name': 'القهوة', 'price': 30.0, 'stock': 15},
        ]
        
        for prod in sample_products:
            self.products.append({
                'id': self.product_id_counter,
                'name': prod['name'],
                'price': prod['price'],
                'stock': prod['stock']
            })
            self.product_id_counter += 1
    
    def setup_ui(self):
        # الشريط العلوي
        self.create_top_bar()
        
        # الإطار الرئيسي
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # النموذج الرئيسي بـ Notebook
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # تبويب الفاتورة
        self.invoice_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.invoice_frame, text="إصدار فاتورة")
        self.setup_invoice_tab()
        
        # تبويب إدارة المنتجات
        self.products_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.products_frame, text="إدارة المنتجات")
        self.setup_products_tab()
        
        # تبويب المصروفات
        self.expenses_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.expenses_frame, text="المصروفات")
        self.setup_expenses_tab()
        
        # تبويب الخزينة
        self.cash_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.cash_frame, text="الخزينة")
        self.setup_cash_tab()
    
    def create_top_bar(self):
        top_frame = ttk.Frame(self.root)
        top_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # معلومات الخزينة الحالية
        self.cash_label = ttk.Label(top_frame, text="الخزينة اليومية: 0.00 ريال", font=('Arial', 12, 'bold'))
        self.cash_label.pack(side=tk.RIGHT)
    
    def setup_invoice_tab(self):
        # الإطار الأيمن - قائمة المنتجات
        right_frame = ttk.LabelFrame(self.invoice_frame, text="اختر المنتج", padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(0,10))
        
        ttk.Label(right_frame, text="البحث عن منتج:").pack(anchor=tk.W)
        self.product_search = ttk.Entry(right_frame)
        self.product_search.pack(fill=tk.X, pady=(0,10))
        self.product_search.bind('<KeyRelease>', self.search_products)
        
        self.products_listbox = tk.Listbox(right_frame, height=15)
        self.products_listbox.pack(fill=tk.BOTH, expand=True, pady=(0,10))
        self.products_listbox.bind('<<ListboxSelect>>', self.select_product)
        
        ttk.Button(right_frame, text="تحديث القائمة", command=self.load_products).pack(fill=tk.X)
        
        # الإطار الأيسر - تفاصيل الفاتورة
        left_frame = ttk.LabelFrame(self.invoice_frame, text="تفاصيل الفاتورة", padding=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # العناصر المضافة
        items_frame = ttk.LabelFrame(left_frame, text="المنتجات المضافة", padding=10)
        items_frame.pack(fill=tk.BOTH, expand=True, pady=(0,10))
        
        # Treeview للعناصر
        columns = ('المنتج', 'الكمية', 'السعر', 'الإجمالي')
        self.items_tree = ttk.Treeview(items_frame, columns=columns, show='headings', height=8)
        
        for col in columns:
            self.items_tree.heading(col, text=col)
            self.items_tree.column(col, width=100)
        
        self.items_tree.pack(fill=tk.BOTH, expand=True)
        
        # أزرار التحكم
        btn_frame = ttk.Frame(items_frame)
        btn_frame.pack(fill=tk.X, pady=(5,0))
        
        ttk.Button(btn_frame, text="حذف", command=self.delete_item).pack(side=tk.RIGHT)
        ttk.Button(btn_frame, text="تعديل الكمية", command=self.edit_quantity).pack(side=tk.RIGHT, padx=(5,0))
        
        # الإجمالي والدفع
        total_frame = ttk.LabelFrame(left_frame, text="الإجمالي والدفع", padding=10)
        total_frame.pack(fill=tk.X)
        
        ttk.Label(total_frame, text="الإجمالي:").grid(row=0, column=1, sticky=tk.E)
        self.total_var = tk.StringVar(value="0.00")
        ttk.Label(total_frame, textvariable=self.total_var, font=('Arial', 14, 'bold')).grid(row=0, column=0)
        
        ttk.Label(total_frame, text="المدفوع:").grid(row=1, column=1, sticky=tk.E, pady=(10,0))
        self.cash_entry = ttk.Entry(total_frame)
        self.cash_entry.grid(row=1, column=0, sticky=tk.EW, pady=(10,0))
        
        ttk.Label(total_frame, text="الباقي:").grid(row=2, column=1, sticky=tk.E)
        self.change_var = tk.StringVar(value="0.00")
        ttk.Label(total_frame, textvariable=self.change_var, font=('Arial', 12, 'bold')).grid(row=2, column=0)
        
        total_frame.grid_columnconfigure(0, weight=1)
        
        # أزرار الفاتورة
        invoice_btn_frame = ttk.Frame(left_frame)
        invoice_btn_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(invoice_btn_frame, text="طباعة الفاتورة", command=self.print_invoice, 
                  style='Accent.TButton').pack(side=tk.RIGHT, padx=(5,0))
        ttk.Button(invoice_btn_frame, text="إلغاء الفاتورة", command=self.clear_invoice).pack(side=tk.RIGHT)
        
        self.load_products()
    
    def setup_products_tab(self):
        # النموذج الإضافة/التعديل
        form_frame = ttk.LabelFrame(self.products_frame, text="إضافة/تعديل منتج", padding=10)
        form_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0,10))
        
        ttk.Label(form_frame, text="اسم المنتج:").grid(row=0, column=1, sticky=tk.W, pady=5)
        self.prod_name = ttk.Entry(form_frame, width=20)
        self.prod_name.grid(row=0, column=0, sticky=tk.EW, pady=5)
        
        ttk.Label(form_frame, text="السعر:").grid(row=1, column=1, sticky=tk.W, pady=5)
        self.prod_price = ttk.Entry(form_frame, width=20)
        self.prod_price.grid(row=1, column=0, sticky=tk.EW, pady=5)
        
        ttk.Label(form_frame, text="المخزون:").grid(row=2, column=1, sticky=tk.W, pady=5)
        self.prod_stock = ttk.Entry(form_frame, width=20)
        self.prod_stock.grid(row=2, column=0, sticky=tk.EW, pady=5)
        
        form_frame.grid_columnconfigure(0, weight=1)
        
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="إضافة", command=self.add_product).pack(side=tk.LEFT, padx=(0,5))
        ttk.Button(btn_frame, text="حفظ التعديل", command=self.update_product).pack(side=tk.LEFT)
        ttk.Button(btn_frame, text="حذف", command=self.delete_product).pack(side=tk.LEFT)
        
        # قائمة المنتجات
        list_frame = ttk.LabelFrame(self.products_frame, text="قائمة المنتجات", padding=10)
        list_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        columns = ('ID', 'الاسم', 'السعر', 'المخزون')
        self.prod_tree = ttk.Treeview(list_frame, columns=columns, show='headings')
        
        for col in columns:
            self.prod_tree.heading(col, text=col)
            self.prod_tree.column(col, width=100)
        
        self.prod_tree.pack(fill=tk.BOTH, expand=True)
        self.prod_tree.bind('<<TreeviewSelect>>', self.select_product_from_tree)
        
        ttk.Button(list_frame, text="تحديث", command=self.refresh_products).pack(pady=5)
        
        self.refresh_products()
    
    def setup_expenses_tab(self):
        # النموذج
        form_frame = ttk.LabelFrame(self.expenses_frame, text="إضافة مصروف", padding=10)
        form_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=(0,10))
        
        ttk.Label(form_frame, text="الوصف:").grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)
        self.exp_desc = ttk.Entry(form_frame, width=30)
        self.exp_desc.grid(row=0, column=0, sticky=tk.EW, padx=5, pady=5)
        
        ttk.Label(form_frame, text="المبلغ:").grid(row=0, column=3, sticky=tk.W, padx=5, pady=5)
        self.exp_amount = ttk.Entry(form_frame, width=15)
        self.exp_amount.grid(row=0, column=2, sticky=tk.EW, padx=5, pady=5)
        
        form_frame.grid_columnconfigure(0, weight=1)
        ttk.Button(form_frame, text="إضافة مصروف", command=self.add_expense).grid(row=0, column=4, padx=10)
        
        # قائمة المصروفات
        tree_frame = ttk.LabelFrame(self.expenses_frame, text="سجل المصروفات", padding=10)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0,10))
        
        columns = ('ID', 'التاريخ', 'الوصف', 'المبلغ')
        self.exp_tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        
        for col in columns:
            self.exp_tree.heading(col, text=col)
            self.exp_tree.column(col, width=120)
        
        self.exp_tree.pack(fill=tk.BOTH, expand=True)
        
        ttk.Button(tree_frame, text="تحديث", command=self.refresh_expenses).pack(pady=5)
        self.refresh_expenses()
    
    def setup_cash_tab(self):
        # معلومات الخزينة
        info_frame = ttk.LabelFrame(self.cash_frame, text="حالة الخزينة اليومية", padding=10)
        info_frame.pack(fill=tk.X, padx=10, pady=(10,10))
        
        ttk.Label(info_frame, text="رصيد الافتتاح:").grid(row=0, column=1, sticky=tk.W, padx=5)
        self.open_balance_var = tk.StringVar(value="0.00")
        ttk.Label(info_frame, textvariable=self.open_balance_var).grid(row=0, column=0)
        
        ttk.Label(info_frame, text="المبيعات:").grid(row=1, column=1, sticky=tk.W, padx=5, pady=(5,0))
        self.sales_var = tk.StringVar(value="0.00")
        ttk.Label(info_frame, textvariable=self.sales_var).grid(row=1, column=0)
        
        ttk.Label(info_frame, text="المصروفات:").grid(row=2, column=1, sticky=tk.W, padx=5, pady=(5,0))
        self.expenses_var = tk.StringVar(value="0.00")
        ttk.Label(info_frame, textvariable=self.expenses_var).grid(row=2, column=0)
        
        ttk.Label(info_frame, text="الرصيد النهائي:").grid(row=3, column=1, sticky=tk.W, padx=5, pady=(5,0))
        self.close_balance_var = tk.StringVar(value="0.00")
        ttk.Label(info_frame, textvariable=self.close_balance_var, font=('Arial', 14, 'bold')).grid(row=3, column=0)
        
        # سجل الخزينة
        tree_frame = ttk.LabelFrame(self.cash_frame, text="سجل الخزينة", padding=10)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0,10))
        
        columns = ('التاريخ', 'رصيد الافتتاح', 'المبيعات', 'المصروفات', 'الرصيد النهائي')
        self.cash_tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        
        for col in columns:
            self.cash_tree.heading(col, text=col)
            self.cash_tree.column(col, width=120)
        
        self.cash_tree.pack(fill=tk.BOTH, expand=True)
        
        ttk.Button(tree_frame, text="تحديث الخزينة", command=self.refresh_cash).pack(pady=5)
        self.refresh_cash()
    
    # دوال الفاتورة
    def load_products(self):
        self.products_listbox.delete(0, tk.END)
        for prod in self.products:
            self.products_listbox.insert(tk.END, f"{prod['name']} - {prod['price']:.2f} ريال")
    
    def search_products(self, event=None):
        search_term = self.product_search.get().lower()
        self.products_listbox.delete(0, tk.END)
        for prod in self.products:
            if search_term in prod['name'].lower():
                self.products_listbox.insert(tk.END, f"{prod['name']} - {prod['price']:.2f} ريال")
    
    def select_product(self, event):
        selection = self.products_listbox.curselection()
        if selection:
            text = self.products_listbox.get(selection[0])
            # استخراج اسم المنتج من النص
            name_price = text.split(' - ')
            name = name_price[0]
            
            # البحث عن المنتج في القائمة
            for prod in self.products:
                if prod['name'] == name:
                    self.selected_product_id = prod['id']
                    self.selected_price = prod['price']
                    
                    # إضافة الكمية
                    qty_window = tk.Toplevel(self.root)
                    qty_window.title("أدخل الكمية")
                    qty_window.geometry("300x150")
                    qty_window.transient(self.root)
                    qty_window.grab_set()
                    
                    ttk.Label(qty_window, text="كمية المنتج:").pack(pady=20)
                    qty_entry = ttk.Entry(qty_window)
                    qty_entry.pack(pady=10)
                    qty_entry.focus()
                    
                    def add_qty():
                        try:
                            qty = int(qty_entry.get())
                            self.add_item_to_invoice(self.selected_product_id, name, self.selected_price, qty)
                            qty_window.destroy()
                        except ValueError:
                            messagebox.showerror("خطأ", "يرجى إدخال رقم صحيح")
                    
                    ttk.Button(qty_window, text="إضافة", command=add_qty).pack(pady=10)
                    qty_entry.bind('<Return>', lambda e: add_qty())
                    break
    
    def add_item_to_invoice(self, prod_id, name, price, qty):
        total = price * qty
        item = {'id': prod_id, 'name': name, 'price': price, 'qty': qty, 'total': total}
        self.current_invoice_items.append(item)
        
        # إضافة للـ Treeview
        self.items_tree.insert('', 'end', values=(name, qty, f'{price:.2f}', f'{total:.2f}'))
        
        self.update_totals()
    
    def update_totals(self):
        self.total_amount = sum(item['total'] for item in self.current_invoice_items)
        self.total_var.set(f"{self.total_amount:.2f}")
    
    def delete_item(self):
        selection = self.items_tree.selection()
        if selection:
            index = self.items_tree.index(selection[0])
            del self.current_invoice_items[index]
            self.items_tree.delete(selection[0])
            self.update_totals()
    
    def edit_quantity(self):
        selection = self.items_tree.selection()
        if selection:
            index = self.items_tree.index(selection[0])
            item = self.current_invoice_items[index]
            
            qty_window = tk.Toplevel(self.root)
            qty_window.title("تعديل الكمية")
            qty_window.geometry("300x150")
            
            ttk.Label(qty_window, text=f"الكمية الحالية: {item['qty']}").pack(pady=10)
            ttk.Label(qty_window, text="الكمية الجديدة:").pack()
            qty_entry = ttk.Entry(qty_window)
            qty_entry.insert(0, item['qty'])
            qty_entry.pack(pady=10)
            qty_entry.focus()
            
            def update_qty():
                try:
                    new_qty = int(qty_entry.get())
                    item['qty'] = new_qty
                    item['total'] = item['price'] * new_qty
                    self.items_tree.item(selection[0], values=(item['name'], new_qty, f'{item["price"]:.2f}', f'{item["total"]:.2f}'))
                    self.update_totals()
                    qty_window.destroy()
                except ValueError:
                    messagebox.showerror("خطأ", "يرجى إدخال رقم صحيح")
            
            ttk.Button(qty_window, text="حفظ", command=update_qty).pack(pady=10)
    
    def print_invoice(self):
        if not self.current_invoice_items:
            messagebox.showwarning("تحذير", "لا توجد منتجات في الفاتورة")
            return
        
        cash_amount = 0
        try:
            cash_amount = float(self.cash_entry.get() or 0)
        except ValueError:
            cash_amount = 0
        
        change_amount = cash_amount - self.total_amount
        
        if change_amount < 0:
            messagebox.showerror("خطأ", "المبلغ المدفوع أقل من الإجمالي")
            return
        
        # حفظ الفاتورة
        invoice_id = self.invoice_id_counter
        self.invoice_id_counter += 1
        
        invoice = {
            'id': invoice_id,
            'date': date.today(),
            'total_amount': self.total_amount,
            'cash_amount': cash_amount,
            'change_amount': change_amount
        }
        self.invoices.append(invoice)
        
        # حفظ العناصر
        for item in self.current_invoice_items:
            self.invoice_items.append({
                'invoice_id': invoice_id,
                'product_id': item['id'],
                'quantity': item['qty'],
                'price': item['price'],
                'total': item['total']
            })
            
            # تحديث المخزون
            for prod in self.products:
                if prod['id'] == item['id']:
                    prod['stock'] -= item['qty']
                    break
        
        # تحديث الخزينة
        self.update_daily_cash(self.total_amount)
        
        # عرض الفاتورة
        self.show_invoice(invoice_id, cash_amount, change_amount)
        
        # تنظيف الفاتورة
        self.clear_invoice()
        
        messagebox.showinfo("نجح", "تم حفظ الفاتورة وطباعتها بنجاح")
    
    def show_invoice(self, invoice_id, cash_amount, change_amount):
        invoice_window = tk.Toplevel(self.root)
        invoice_window.title(f"فاتورة رقم {invoice_id}")
        invoice_window.geometry("500x700")
        
        text = f"""
*** فاتورة بيع ***
رقم الفاتورة: {invoice_id}
التاريخ: {date.today()}

{'='*40}

"""
        for i, item in enumerate(self.current_invoice_items, 1):
            text += f"{i}. {item['name']}\n"
            text += f"   الكمية: {item['qty']} × {item['price']:.2f} = {item['total']:.2f}\n"
        
        text += f"""
{'='*40}
الإجمالي: {self.total_amount:.2f} ريال
المدفوع: {cash_amount:.2f} ريال
الباقي:   {cash_amount - self.total_amount:.2f} ريال

شكراً لكم على زيارتكم
*** نظام الكاشير ***
        """
        
        text_widget = tk.Text(invoice_window, wrap=tk.WORD, font=('Arial', 12))
        text_widget.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        text_widget.insert(tk.END, text)
        text_widget.config(state=tk.DISABLED)
        
        ttk.Button(invoice_window, text="طباعة", command=lambda: self.print_receipt(text)).pack(pady=10)
    
    def print_receipt(self, text):
        try:
            from tkinter import messagebox
            messagebox.showinfo("طباعة", "تم إرسال الفاتورة للطابعة!\n(هذه محاكاة)")
        except:
            messagebox.showinfo("طباعة", "للطباعة الحقيقية، استخدم مكتبة python-escpos أو win32print")
    
    def clear_invoice(self):
        self.current_invoice_items.clear()
        for item in self.items_tree.get_children():
            self.items_tree.delete(item)
        self.total_var.set("0.00")
        self.cash_entry.delete(0, tk.END)
        self.change_var.set("0.00")
    
    # دوال إدارة المنتجات
    def refresh_products(self):
        for item in self.prod_tree.get_children():
            self.prod_tree.delete(item)
        
        for prod in self.products:
            self.prod_tree.insert('', 'end', values=(prod['id'], prod['name'], f"{prod['price']:.2f}", prod['stock']))
    
    def select_product_from_tree(self, event):
        selection = self.prod_tree.selection()
        if selection:
            item = self.prod_tree.item(selection[0])
            values = item['values']
            self.prod_name.delete(0, tk.END)
            self.prod_name.insert(0, values[1])
            self.prod_price.delete(0, tk.END)
            self.prod_price.insert(0, values[2])
            self.prod_stock.delete(0, tk.END)
            self.prod_stock.insert(0, values[3])
            self.selected_prod_id = values[0]
    
    def add_product(self):
        name = self.prod_name.get()
        price = float(self.prod_price.get() or 0)
        stock = int(self.prod_stock.get() or 0)
        
        if not name or price <= 0 or stock < 0:
            messagebox.showerror("خطأ", "يرجى إدخال بيانات صحيحة")
            return
        
        self.products.append({
            'id': self.product_id_counter,
            'name': name,
            'price': price,
            'stock': stock
        })
        self.product_id_counter += 1
        
        messagebox.showinfo("نجح", "تم إضافة المنتج بنجاح")
        self.refresh_products()
        self.clear_product_form()
    
    def update_product(self):
        if hasattr(self, 'selected_prod_id'):
            name = self.prod_name.get()
            price = float(self.prod_price.get() or 0)
            stock = int(self.prod_stock.get() or 0)
            
            if not name or price <= 0 or stock < 0:
                messagebox.showerror("خطأ", "يرجى إدخال بيانات صحيحة")
                return
            
            for prod in self.products:
                if prod['id'] == self.selected_prod_id:
                    prod['name'] = name
                    prod['price'] = price
                    prod['stock'] = stock
                    break
            
            messagebox.showinfo("نجح", "تم تحديث المنتج بنجاح")
            self.refresh_products()
            self.clear_product_form()
    
    def delete_product(self):
        if hasattr(self, 'selected_prod_id'):
            # حذف المنتج من القائمة
            self.products = [p for p in self.products if p['id'] != self.selected_prod_id]
            
            messagebox.showinfo("نجح", "تم حذف المنتج بنجاح")
            self.refresh_products()
            self.clear_product_form()
    
    def clear_product_form(self):
        self.prod_name.delete(0, tk.END)
        self.prod_price.delete(0, tk.END)
        self.prod_stock.delete(0, tk.END)
    
    # دوال المصروفات
    def add_expense(self):
        desc = self.exp_desc.get()
        amount = float(self.exp_amount.get() or 0)
        
        if not desc or amount <= 0:
            messagebox.showerror("خطأ", "يرجى إدخال وصف ومبلغ صحيح")
            return
        
        self.expenses.append({
            'id': self.expense_id_counter,
            'date': date.today(),
            'description': desc,
            'amount': amount
        })
        self.expense_id_counter += 1
        
        # تحديث الخزينة
        self.update_daily_cash(0, amount)
        
        messagebox.showinfo("نجح", "تم إضافة المصروف بنجاح")
        self.exp_desc.delete(0, tk.END)
        self.exp_amount.delete(0, tk.END)
        self.refresh_expenses()
    
    def refresh_expenses(self):
        for item in self.exp_tree.get_children():
            self.exp_tree.delete(item)
        
        for exp in self.expenses:
            self.exp_tree.insert('', 'end', values=(exp['id'], exp['date'], exp['description'], f"{exp['amount']:.2f}"))
    
    # دوال الخزينة
    def update_daily_cash(self, sales_amount=0, expense_amount=0):
        today = date.today()
        
        if today not in self.daily_cash:
            self.daily_cash[today] = {
                'opening_balance': 0,
                'sales_total': 0,
                'expenses_total': 0
            }
        
        self.daily_cash[today]['sales_total'] += sales_amount
        self.daily_cash[today]['expenses_total'] += expense_amount
    
    def refresh_cash(self):
        today = date.today()
        
        # تحديث معلومات اليوم
        if today in self.daily_cash:
            data = self.daily_cash[today]
            opening = data['opening_balance']
            sales = data['sales_total']
            expenses = data['expenses_total']
        else:
            opening = 0
            sales = 0
            expenses = 0
        
        closing = opening + sales - expenses
        
        self.open_balance_var.set(f"{opening:.2f}")
        self.sales_var.set(f"{sales:.2f}")
        self.expenses_var.set(f"{expenses:.2f}")
        self.close_balance_var.set(f"{closing:.2f}")
        
        # تحديث جدول الخزينة
        for item in self.cash_tree.get_children():
            self.cash_tree.delete(item)
        
        for cash_date, cash_data in self.daily_cash.items():
            opening = cash_data['opening_balance']
            sales = cash_data['sales_total']
            expenses = cash_data['expenses_total']
            closing = opening + sales - expenses
            
            self.cash_tree.insert('', 'end', values=(
                cash_date,
                f"{opening:.2f}",
                f"{sales:.2f}",
                f"{expenses:.2f}",
                f"{closing:.2f}"
            ))

if __name__ == "__main__":
    root = tk.Tk()
    app = CashierApp(root)
    root.mainloop()