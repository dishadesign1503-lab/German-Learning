"""Insert ../topics.js into ../index.html between the TOPICS markers."""
import os, re
here = os.path.dirname(os.path.abspath(__file__))
idx = os.path.join(here, '..', 'index.html')
js = open(os.path.join(here, '..', 'topics.js'), encoding='utf-8').read().strip()
s = open(idx, encoding='utf-8').read()
a, b = '/*TOPICS-START*/', '/*TOPICS-END*/'
i, j = s.index(a), s.index(b)
s = s[:i + len(a)] + js.replace('</', '<\\/') + s[j:]
open(idx, 'w', encoding='utf-8').write(s)
print('merged', len(js), 'chars')
