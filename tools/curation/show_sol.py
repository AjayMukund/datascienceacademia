import re
import sys

t = open(r'e:/Projects/Data_Science_Academia/content/lessons/' + sys.argv[1], encoding='utf-8').read()
for key in sys.argv[2:]:
    m = re.search(r"L\['" + re.escape(key) + r"'\]", t)
    end = t.find("\nL['", m.end())
    seg = t[m.end():end if end > 0 else len(t)]
    s = re.search(r"type: 'exercise'.*?solution: `((?:\\`|[^`])*)`", seg, re.S)
    line = t.count('\n', 0, m.end() + s.start(1)) + 1
    print(f'======== {key} solution (starts line {line})')
    for i, l in enumerate(s.group(1).split('\n')):
        print(f'{line + i:5d} {l}')
