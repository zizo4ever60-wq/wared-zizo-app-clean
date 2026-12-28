from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.core.text import LabelBase
from kivy.clock import Clock
import os, threading

FORMS = {
    'ا': (chr(0xFE8D),chr(0xFE8E),chr(0xFE8D),chr(0xFE8E)),
    'ب': (chr(0xFE8F),chr(0xFE90),chr(0xFE91),chr(0xFE92)),
    'ت': (chr(0xFE95),chr(0xFE96),chr(0xFE97),chr(0xFE98)),
    'ث': (chr(0xFE99),chr(0xFE9A),chr(0xFE9B),chr(0xFE9C)),
    'ج': (chr(0xFE9D),chr(0xFE9E),chr(0xFE9F),chr(0xFEA0)),
    'ح': (chr(0xFEA1),chr(0xFEA2),chr(0xFEA3),chr(0xFEA4)),
    'خ': (chr(0xFEA5),chr(0xFEA6),chr(0xFEA7),chr(0xFEA8)),
    'د': (chr(0xFEA9),chr(0xFEAA),chr(0xFEA9),chr(0xFEAA)),
    'ذ': (chr(0xFEAB),chr(0xFEAC),chr(0xFEAB),chr(0xFEAC)),
    'ر': (chr(0xFEAD),chr(0xFEAE),chr(0xFEAD),chr(0xFEAE)),
    'ز': (chr(0xFEAF),chr(0xFEB0),chr(0xFEAF),chr(0xFEB0)),
    'س': (chr(0xFEB1),chr(0xFEB2),chr(0xFEB3),chr(0xFEB4)),
    'ش': (chr(0xFEB5),chr(0xFEB6),chr(0xFEB7),chr(0xFEB8)),
    'ص': (chr(0xFEB9),chr(0xFEBA),chr(0xFEBB),chr(0xFEBC)),
    'ض': (chr(0xFEBD),chr(0xFEBE),chr(0xFEBF),chr(0xFEC0)),
    'ط': (chr(0xFEC1),chr(0xFEC2),chr(0xFEC3),chr(0xFEC4)),
    'ظ': (chr(0xFEC5),chr(0xFEC6),chr(0xFEC7),chr(0xFEC8)),
    'ع': (chr(0xFEC9),chr(0xFECA),chr(0xFECB),chr(0xFECC)),
    'غ': (chr(0xFECD),chr(0xFECE),chr(0xFECF),chr(0xFED0)),
    'ف': (chr(0xFED1),chr(0xFED2),chr(0xFED3),chr(0xFED4)),
    'ق': (chr(0xFED5),chr(0xFED6),chr(0xFED7),chr(0xFED8)),
    'ك': (chr(0xFED9),chr(0xFEDA),chr(0xFEDB),chr(0xFEDC)),
    'ل': (chr(0xFEDD),chr(0xFEDE),chr(0xFEDF),chr(0xFEE0)),
    'م': (chr(0xFEE1),chr(0xFEE2),chr(0xFEE3),chr(0xFEE4)),
    'ن': (chr(0xFEE5),chr(0xFEE6),chr(0xFEE7),chr(0xFEE8)),
    'ه': (chr(0xFEE9),chr(0xFEEA),chr(0xFEEB),chr(0xFEEC)),
    'و': (chr(0xFEED),chr(0xFEEE),chr(0xFEED),chr(0xFEEE)),
    'ي': (chr(0xFEF1),chr(0xFEF2),chr(0xFEF3),chr(0xFEF4)),
    'ة': (chr(0xFE93),chr(0xFE94),chr(0xFE93),chr(0xFE94)),
    'ى': (chr(0xFEF0),chr(0xFEF0),chr(0xFEF0),chr(0xFEF0)),
}
NON_JOIN = set('ادذرزوة')
CACHE = {}

def is_arabic(s):
    for ch in str(s):
        if 0x600 <= ord(ch) <= 0x6FF:
            return True
    return False

def fix(t):
    try:
        t = str(t)
        if t in CACHE:
            return CACHE[t]
        if not is_arabic(t):
            CACHE[t] = t
            return t
        words = t.split(' ')
        out = []
        for word in words:
            if not is_arabic(word):
                out.append(word)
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
            out.append(''.join(res)[::-1])
        arabic_words = [w for w in out if is_arabic(w) or any(0xFE80 <= ord(c) <= 0xFEFF for c in w)]
        rev = arabic_words[::-1]
        idx = 0
        final = []
        for w in out:
            if is_arabic(w) or any(0xFE80 <= ord(c) <= 0xFEFF for c in w):
                final.append(rev[idx])
                idx += 1
            else:
                final.append(w)
        result = ' '.join(final)
        CACHE[t] = result
        return result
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
        root = BoxLayout(orientation='vertical', padding=10, spacing=10)
        self.search = TextInput(hint_text=fix('ابحث عن شركة...'), size_hint_y=None, height=50, multiline=False, **F())
        self.search.bind(text=self.on_search)
        root.add_widget(self.search)
        self.list_box = BoxLayout(orientation='vertical', size_hint_y=None, spacing=5)
        self.list_box.bind(minimum_height=self.list_box.setter('height'))
        scroll = ScrollView()
        scroll.add_widget(self.list_box)
        root.add_widget(scroll)
        self.list_box.add_widget(Label(text=fix('جاري تحميل الشركات...'), size_hint_y=None, height=40, **F()))
        Clock.schedule_once(lambda dt: self.load_data(), 0.5)
        return root

    def load_data(self):
        def worker():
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
            Clock.schedule_once(lambda dt: self.show_companies(self.companies), 0)
        threading.Thread(target=worker, daemon=True).start()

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
