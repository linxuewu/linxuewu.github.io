from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen
from http.client import HTTPException


class ScholarTable(HTMLParser):
    active = False
    cell = False
    count = None

    def handle_starttag(self, tag, attrs):
        if tag == 'table':
            self.active = dict(attrs).get('id') == 'gsc_rsb_st'
        if self.active and tag == 'tr':
            self.row = []
        if self.active and tag in ('td', 'th'):
            self.row.append('')
            self.cell = True

    def handle_data(self, text):
        if self.cell:
            self.row[-1] += text.strip()

    def handle_endtag(self, tag):
        if tag in ('td', 'th'):
            self.cell = False
        if tag == 'table':
            self.active = False
        if self.active and tag == 'tr' and len(self.row) >= 2:
            if self.row[1] == 'All':
                self.all_first = True
            if self.row[0] in ('Citations', 'Cited by') and getattr(self, 'all_first', False):
                value = self.row[1].replace(',', '')
                if value.isdecimal():
                    self.count = int(value)


parser = ScholarTable()
try:
    with urlopen('https://scholar.google.com/citations?user=pfXQwcQAAAAJ&hl=en', timeout=20) as response:
        parser.feed(response.read().decode('utf-8', 'replace'))
except (OSError, HTTPException) as error:
    print(f'::warning::Scholar unavailable: {error}')
if parser.count:
    print(f'Scholar total: {parser.count}')
    Path('citations.json').write_text(f'{parser.count}\n')
else:
    print('::warning::No verified total; retaining previous count.')
