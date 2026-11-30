"""course_audit.py <prefix> [content-file] — titles vs seed page, section-type counts, code-block languages, odd strings."""
import re
import sys
from collections import Counter
from pathlib import Path

R = Path(r'e:/Projects/Data_Science_Academia')
prefix = sys.argv[1]
cf = sys.argv[2] if len(sys.argv) > 2 else f'{prefix}-content.js'
c = (R / 'content/lessons' / cf).read_text(encoding='utf-8')
s = (R / f'admin/seed-{prefix}-course.html').read_text(encoding='utf-8')
ct = dict(re.findall(r"L\['(" + prefix + r"-w\d-l\d)'\] = \{\s*(?:\w+: [^\n]*\n\s*)*title: '((?:[^'\\]|\\.)*)'", c))
st = dict(re.findall(r"\['(" + prefix + r"-w\d-l\d)',\s*'((?:[^'\\]|\\.)*)'", s))
for k in sorted(set(ct) | set(st)):
    if ct.get(k) != st.get(k):
        print('TITLE DIFF', k, '|', ct.get(k), '|', st.get(k))
print('lessons content/seed:', len(ct), len(st))
print('section types:', Counter(re.findall(r"\{\s*type:\s*'(\w+)'", c)))
print('code langs:', Counter(re.findall(r"type:\s*'code',\s*lang:\s*'(\w+)'", c)), 'code w/o lang:', len(re.findall(r"type:\s*'code',\s*(?!lang)", c)))
print('single-quoted src:', len(re.findall(r"src:\s*'", c)), ' out fields:', len(re.findall(r"\bout:\s*`", c)))
print('<pre> in text:', c.count('<pre'), ' solutions:', len(re.findall(r"solution:\s*`", c)), ' single-quoted solutions:', len(re.findall(r"solution:\s*'", c)))
print('duration_mins:', c.count('duration_mins'), ' personal:', len(re.findall(r'Ajay|ajay|Mukund', c)), ' £:', c.count('£'), ' GST:', c.count('GST'))
