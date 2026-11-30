"""print code blocks: show_block.py file.js key#n [key#n ...]   (line numbers are file lines)"""
import sys
sys.path.insert(0, r'e:/Projects/Data_Science_Academia/tools')
from lesson_runner import blocks, LESSONS
text = (LESSONS / sys.argv[1]).read_text(encoding='utf-8')
want = set(sys.argv[2:])
for key, n, src, ospan, shown, close in blocks(text):
    if f"{key}#{n}" in want or key in want:
        line = text[:close].count('\n') + 1
        print(f"======== {key}#{n}  (ends line {line})")
        print(src)
