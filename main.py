from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.core.text import LabelBase
import os, re

FORMS = {
    'ا': ('\uFE8D','\uFE8E','\uFE8D','\uFE8E'),
    'ب': ('\uFE8F','\uFE90','\uFE91','\uFE92'),
    'ت': ('\uFE95','\uFE96','\uFE97','\uFE98'),
    'ث': ('\uFE99','\uFE9A','\uFE9B','\uFE9C'),
    'ج': ('\uFE9D','\uFE9E','\uFE9F','\uFEA0'),
    'ح': ('\uFEA1','\uFEA2','\uFEA3','\uFEA4'),
    'خ': ('\uFEA5','\uFEA6','\uFEA7','\uFEA8'),
    'د': ('\uFEA9','\uFEAA','\uFEA9','\uFEAA'),
    'ذ': ('\uFEAB','\uFEAC','\uFEAB','\uFEAC'),
    'ر': ('\uFEAD','\uFEAE','\uFEAD','\uFEAE'),
    'ز': ('\uFEAF','\uFEB0','\uFEAF','\uFEB0'),
    'س': ('\uFEB1','\uFEB2','\uFEB3','\uFEB4'),
    'ش': ('\uFEB5','\uFEB6','\uFEB7','\uFEB8'),
    'ص': ('\uFEB9','\uFEBA','\uFEBB','\uFEBC'),
    'ض': ('\uFEBD','\uFEBE','\uFEBF','\uFEC0'),
    'ط': ('\uFEC1','\uFEC2','\uFEC3','\uFEC4'),
    'ظ': ('\uFEC5','\uFEC6','\uFEC7','\uFEC8'),
    'ع': ('\uFEC9','\uFECA','\uFECB','\uFECC'),
    'غ': ('\uFECD','\uFECE','\uFECF','\uFED0'),
    'ف': ('\uFED1','\uFED2','\uFED3','\uFED4'),
    'ق': ('\uFED5','\uFED6','\uFED7','\uFED8'),
    'ك': ('\uFED9','\uFEDA','\uFEDB','\uFEDC'),
    'ل': ('\uFEDD','\uFEDE','\uFEDF','\uFEE0'),
    'م': ('\uFEE1','\uFEE2','\uFEE3','\uFEE4'),
    'ن': ('\uFEE5','\uFEE6','\uFEE7','\uFEE8'),
    'ه': ('\uFEE9','\uFEEA','\uFEEB','\uFEEC'),
    'و': ('\uFEED','\uFEEE','\uFEED','\uFEEE'),
    'ي': ('\uFEF1','\uFEF2','\uFEF3','\uFEF4'),
    'ة': ('\uFE93','\uFE94','\uFE93','\uFE94'),
    'ى': ('\uFEF0','\uFEF0','\uFEF0','\uFEF0'),
}
NON_JOIN = set('ادذرزوة')

def fix(t):
    try:
        t = str(t)
        if not re.search(r'[\u0600-\u06FF]', t):
            return t
        words = t.split(' ')
        out_words = []
        for word in words:
            if not re.search(r'[\u0600-\u06FF]', word):
                out_words.append(word)
                continue
            res = []
            for i, ch in enumerate(word):
                if ch not in FORMS:
                    res.append(ch)
                    continue
                prev_c = i > 0 and word[i-1] in FORMS and word[i-1] not in NON_JOIN
                next_c = i < len(word)-1 and word[i+1] in FORMS and ch not in NON_JOIN
                iso, fin, ini, med = FORMS[ch]
                if prev_c and next_c:
                    res.append(med)
                elif prev_c:
                    res.append(fin)
                elif next_c:
                    res.append(ini)
                else:
                    res.append(iso)
            out_words.append(''.join(res)[::-1])
        arabic = [w for w in out_words if re.search(r'[\u0600-\u06FF\uFE80-\uFEFF]', w)]
        rev = arabic[::-1]
        idx = 0
        final = []
        for w in out_words:
            if re.search(r'[\u0600-\u06FF\uFE80-\uFEFF]', w):
                final.append(rev[idx])
                idx += 1
            else:
                final.append(w)
        return ' '.join(final)
    except Exception:
        return str(t)

try:
    base = os.path.dirname(os.path.abspath(__file__))
except:
    base = '.'

FONT = None
try:
    font_path = os.path.join(base, 'arabic.ttf')
    if os.path.exists(font_path):
        LabelBase.register(name='Arabic', fn_regular=font_path, fn_bold=font_path)
        FONT = 'Arabic'
except Exception as e:
    FONT = None

def F():
    return {'font_name': FONT, 'bold': True} if FONT else {'bold': True}

class WaredApp(App):
    def build(self):
        self.companies = []
        self.items_by_company = {}
        try:
            from openpyxl import load_workbook
            path = os.path.join(base, 'Sheet_clean.xlsx')
            if not os.path.exists(path):
                path = 'Sheet_clean.xlsx'
            wb = load_workbook(path, read_only=True, data_only=True)
            ws_g = wb['groups']
            for row in ws_g.iter_rows(min_row=2, values_only=True):
                if row and len(row) > 1 and row[1] and str(row[1]).strip():
                    self.companies.append(str(row[1]).strip())
            ws_m = wb['materials']
            for row in ws_m.iter_rows(min_row=2, values_only=True):
                if not row or len(row) < 3:
                    continue
                comp = str(row[2]).strip() if row[2] else ''
                name = str(row[1]).strip() if row[1] else ''
                if comp and name:
                    self.items_by_company.setdefault(comp, []).append(name)
        except Exception as e:
            self.companies = [f'Error: {e}']
        try:
            return self.make_ui()
        except Exception as e:
            return Label(text=f'Error: {e}', **F())

    def make_ui(self):
        root = BoxLayout(orientation='vertical', padding=10, spacing=10)
        self.search = TextInput(hint_text=fix('ابحث عن شركة...'), size_hint_y=None, height=50, multiline=False, **F())
        self.search.bind(text=self.on_search)
        root.add_widget(self.search)
        self.list_box = BoxLayout(orientation='vertical', size_hint_y=None, spacing=5)
        self.list_box.bind(minimum_height=self.list_box.setdefault('height') if False else self.list_box.setter('height'))
        scroll = ScrollView()
        scroll.add_widget(self.list_box)
        root.add_widget(scroll)
        self.show_companies(self.companies)
        return root

    def show_companies(self, comps):
        self.list_box.clear_widgets()
        self.list_box.add_widget(Label(text=fix(f'شركات: {len(self.companies)} | أصناف: {sum(len(v) for v in self.items_by_company.values())}'), size_hint_y=None, height=40, **F()))
        for c in comps[:500]:
            b = Button(text=fix(c), size_hint_y=None, height=55, **F())
            b.bind(on_press=lambda btn, comp=c: self.show_items(comp))
            self.list_box.add_widget(b)

    def show_items(self, comp):
        self.list_box.clear_widgets()
        back = Button(text=fix('رجوع للشركات'), size_hint_y=None, height=55, **F())
        back.bind(on_press=lambda x: self.show_companies(self.companies))
        self.list_box.add_widget(back)
        items = self.items_by_company.get(comp.strip(), [])
        if not items:
            for k in self.items_by_company.keys():
                if k.strip().lower() == comp.strip().lower():
                    items = self.items_by_company[k]
                    break
        self.list_box.add_widget(Label(text=fix(f'{comp} - {len(items)} صنف'), size_hint_y=None, height=40, **F()))
        for it in items[:1000]:
            self.list_box.add_widget(Label(text=fix(it), size_hint_y=None, height=40, **F()))

    def on_search(self, inst, text):
        if text.strip() == '':
            self.show_companies(self.companies)
        else:
            filtered = [c for c in self.companies if text.lower() in c.lower()]
            self.show_companies(filtered)

if __name__ == '__main__':
    WaredApp().run()
