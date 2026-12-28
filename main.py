from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from openpyxl import load_workbook
import os

class WaredApp(App):
    def build(self):
        self.companies = []
        self.items_by_company = {}
        try:
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Sheet_clean.xlsx')
            if not os.path.exists(path):
                path = 'Sheet_clean.xlsx'
            wb = load_workbook(path, read_only=True, data_only=True)
            ws_g = wb['groups']
            for row in ws_g.iter_rows(min_row=2, values_only=True):
                if row[1]:
                    self.companies.append(str(row[1]))
            ws_m = wb['materials']
            for row in ws_m.iter_rows(min_row=2, values_only=True):
                comp = str(row[2]) if row[2] else ''
                name = str(row[1]) if row[1] else ''
                if comp and name:
                    self.items_by_company.setdefault(comp, []).append(name)
        except Exception as e:
            self.companies = [f'Error: {e}']

        root = BoxLayout(orientation='vertical', padding=10, spacing=10)
        self.search = TextInput(hint_text='ابحث عن شركة...', size_hint_y=None, height=50, multiline=False)
        self.search.bind(text=self.on_search)
        root.add_widget(self.search)
        self.list_box = BoxLayout(orientation='vertical', size_hint_y=None, spacing=5)
        self.list_box.bind(minimum_height=self.list_box.setter('height'))
        scroll = ScrollView()
        scroll.add_widget(self.list_box)
        root.add_widget(scroll)
        self.show_companies(self.companies)
        return root

    def show_companies(self, comps):
        self.list_box.clear_widgets()
        for c in comps[:500]:
            b = Button(text=c, size_hint_y=None, height=55)
            b.bind(on_press=lambda btn, comp=c: self.show_items(comp))
            self.list_box.add_widget(b)

    def show_items(self, comp):
        self.list_box.clear_widgets()
        back = Button(text='رجوع للشركات', size_hint_y=None, height=55)
        back.bind(on_press=lambda x: self.show_companies(self.companies))
        self.list_box.add_widget(back)
        items = self.items_by_company.get(comp, [])
        self.list_box.add_widget(Label(text=f'{comp} - {len(items)} صنف', size_hint_y=None, height=40))
        for it in items[:1000]:
            self.list_box.add_widget(Label(text=it, size_hint_y=None, height=40))

    def on_search(self, inst, text):
        if text.strip() == '':
            self.show_companies(self.companies)
        else:
            filtered = [c for c in self.companies if text.lower() in c.lower()]
            self.show_companies(filtered)

WaredApp().run()
