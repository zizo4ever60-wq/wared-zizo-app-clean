from kivy.app import App
from kivy.uix.label import Label
import os, html

try:
    base = os.path.dirname(os.path.abspath(__file__))
except:
    base = '.'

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

        self.html_path = os.path.join(base, 'index.html')
        try:
            self.make_html(self.html_path)
        except Exception as e:
            return Label(text=f'Error HTML: {e}')

        try:
            self.open_webview_on_ui_thread()
        except Exception as e:
            return Label(text=f'Error: {e}\nCompanies: {len(self.companies)}')

        return Label(text='Loading...')

    def open_webview_on_ui_thread(self):
        from jnius import autoclass, JavaClass, java_method

        html_path = self.html_path

        class ShowRunnable(JavaClass):
            __javaclass__ = 'java/lang/Runnable'

            @java_method('()V')
            def run(self):
                try:
                    PythonActivity = autoclass('org.kivy.android.PythonActivity')
                    activity = PythonActivity.mActivity
                    WebView = autoclass('android.webkit.WebView')
                    wv = WebView(activity)
                    wv.getSettings().setJavaScriptEnabled(True)
                    wv.loadUrl('file://' + html_path)
                    activity.setContentView(wv)
                except Exception as e:
                    pass

        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        activity = PythonActivity.mActivity
        runnable = ShowRunnable()
        activity.runOnUiThread(runnable)

    def make_html(self, html_path):
        total_items = sum(len(v) for v in self.items_by_company.values())
        parts = []
        parts.append('<!DOCTYPE html><html dir="rtl" lang="ar"><head><meta charset="utf-8">')
        parts.append('<meta name="viewport" content="width=device-width, initial-scale=1">')
        parts.append('<style>body{font-family:sans-serif;background:#111;color:#fff;margin:0;padding:10px}input{width:100%;height:50px;font-size:18px;padding:10px;border-radius:10px;border:0;box-sizing:border-box}.comp{background:#222;padding:15px;margin:8px 0;border-radius:10px;font-size:18px;font-weight:bold}.items{display:none;background:#1a1a1a;padding:10px;border-radius:10px;margin:5px 0}.item{padding:8px;border-bottom:1px solid #333;font-size:16px}.head{font-size:16px;text-align:center;padding:10px;color:#aaa}</style></head><body>')
        parts.append('<input id="q" placeholder="ابحث عن شركة..." oninput="f()">')
        parts.append(f'<div class="head">شركات: {len(self.companies)} | أصناف: {total_items}</div>')
        for idx, comp in enumerate(self.companies[:2000]):
            items = self.items_by_company.get(comp, [])
            parts.append(f'<div class="comp" data-name="{html.escape(comp)}" onclick="toggle({idx})">{html.escape(comp)} - {len(items)} صنف</div>')
            parts.append(f'<div class="items" id="items{idx}">')
            for it in items[:2000]:
                parts.append(f'<div class="item">{html.escape(it)}</div>')
            parts.append('</div>')
        parts.append('<script>function f(){var q=document.getElementById("q").value.trim();document.querySelectorAll(".comp").forEach(function(c){c.style.display=c.dataset.name.indexOf(q)>-1?"block":"none";});}function toggle(i){var e=document.getElementById("items"+i);e.style.display=e.style.display=="block"?"none":"block";}</script>')
        parts.append('</body></html>')
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(''.join(parts))

if __name__ == '__main__':
    WaredApp().run()
