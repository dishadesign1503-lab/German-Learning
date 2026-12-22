"""Validate topic text files and build topics.js.

Usage:
  python build_topics.py --check FILE.txt [...]   # validate only, print problems
  python build_topics.py                          # validate all *.txt here and write ../topics.js
"""
import sys, os, re, json, glob

KINDS = {'G': 8, 'T': 6, 'B': 6, 'R': 8, 'C': 10, 'S': 5, 'M': 3}
HEAD = ['lv', 'n', 't', 'de', 'en', 'ic', 'rule']

def words(s):
    return [re.sub(r'[.,!?;:«»"“”„]', '', w) for w in s.split()]

def parse(path):
    errs, topics = [], []
    cur = None; st = None
    seen = set()
    for ln, raw in enumerate(open(path, encoding='utf-8').read().splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith('//'):
            continue
        where = f'{os.path.basename(path)}:{ln}'
        if '`' in line or '${' in line or '\\' in line:
            errs.append(f'{where}: no backticks, ${{ or backslashes allowed')
        if line.startswith('@topic'):
            cur = {'id': line.split()[1], 'rows': [], 'sets': []}; topics.append(cur); st = None; continue
        if cur is None:
            errs.append(f'{where}: text before @topic'); continue
        if line.startswith('@set'):
            st = {'t': line[4:].strip(), 'q': []}; cur['sets'].append(st); continue
        m = re.match(r'^(lv|n|t|de|en|ic|rule|row):\s*(.*)$', line)
        if m and st is None:
            k, v = m.groups()
            if k == 'row':
                p = [x.strip() for x in v.split('|')]
                if len(p) != 2: errs.append(f'{where}: row needs "German | English"')
                cur['rows'].append(p)
            else:
                cur[k] = v
            continue
        if st is None:
            errs.append(f'{where}: item before @set'); continue
        f = [x.strip() for x in line.split('|')]
        k = f[0]
        if k not in KINDS:
            errs.append(f'{where}: unknown kind {k!r}'); continue
        if len(f) != KINDS[k]:
            errs.append(f'{where}: {k} needs {KINDS[k]} fields separated by |, got {len(f)}'); continue
        if any(x == '' for x in f):
            errs.append(f'{where}: empty field'); continue
        it = None
        try:
            if k == 'G':
                _, p, s, a, w1, w2, en, why = f
                if s.count('_') != 1: errs.append(f'{where}: sentence needs exactly one _')
                if len({a, w1, w2}) != 3: errs.append(f'{where}: answer and wrong options must all differ')
                it = dict(k='gap', p=p, s=s, a=a, o=[a, w1, w2], en=en, why=why); key = s
            elif k == 'T':
                _, p, s, a, en, why = f
                if s.count('_') != 1: errs.append(f'{where}: sentence needs exactly one _')
                if len(a.split()) > 2: errs.append(f'{where}: typed answer max 2 words')
                it = dict(k='tg', p=p, s=s, a=a, en=en, why=why); key = s
            elif k == 'B':
                _, p, en, de, x, why = f
                n = len(de.split())
                if not 3 <= n <= 14: errs.append(f'{where}: build sentence must have 3-14 words (has {n})')
                xs = x.split()
                if not 1 <= len(xs) <= 3: errs.append(f'{where}: give 1-3 distractor tiles')
                ws = set(words(de))
                for d in xs:
                    if re.sub(r'[.,!?]', '', d) in ws: errs.append(f'{where}: distractor {d!r} is also in the sentence')
                it = dict(k='build', p=p, en=en, de=de, x=xs, why=why); key = de
            elif k == 'R':
                _, p, q, a, w1, w2, en, why = f
                if len({a, w1, w2}) != 3: errs.append(f'{where}: replies must all differ')
                it = dict(k='reply', who=p, q=q, a=a, o=[a, w1, w2], en=en, why=why); key = q + a
            elif k == 'C':
                _, p, s, lab, labEn, a, w1, w2, en, why = f
                for part in (a, w1, w2):
                    if part not in s: errs.append(f'{where}: part {part!r} is not in the sentence')
                if len({a, w1, w2}) != 3: errs.append(f'{where}: parts must all differ')
                it = dict(k='role', p=p, s=s, lab=lab, labEn=labEn, a=a, o=[a, w1, w2], en=en, why=why); key = s + a
            elif k == 'S':
                _, A, Bc, items, why = f
                its = []
                for t in items.split(';'):
                    t = t.strip()
                    mm = re.match(r'^(.+)/([01])$', t)
                    if not mm: errs.append(f'{where}: sort item {t!r} must look like word/0 or word/1'); continue
                    its.append([mm.group(1).strip(), int(mm.group(2))])
                if len(its) != 6: errs.append(f'{where}: sort needs exactly 6 items')
                if sum(1 for x in its if x[1] == 0) < 2 or sum(1 for x in its if x[1] == 1) < 2: errs.append(f'{where}: each sort category needs 2+ items')
                it = dict(k='sort', cats=[['🅰️', A], ['🅱️', Bc]], items=its, why=why); key = items
            elif k == 'M':
                _, pairs, why = f
                ps = []
                for t in pairs.split(';'):
                    if '=' not in t: errs.append(f'{where}: match pair {t!r} must be emoji=German'); continue
                    e, d = [x.strip() for x in t.split('=', 1)]
                    ps.append([e, d, ''])
                if not 4 <= len(ps) <= 5: errs.append(f'{where}: match needs 4-5 pairs')
                if len({x[0] for x in ps}) != len(ps) or len({x[1] for x in ps}) != len(ps): errs.append(f'{where}: match emojis and words must be unique')
                it = dict(k='match', w=ps, why=why); key = pairs
        except Exception as e:
            errs.append(f'{where}: {e}'); continue
        if key in seen: errs.append(f'{where}: duplicate question')
        seen.add(key)
        st['q'].append(it)
    for t in topics:
        for h in HEAD:
            if not t.get(h): errs.append(f'{t["id"]}: missing header {h}:')
        if not 4 <= len(t['rows']) <= 12: errs.append(f'{t["id"]}: needs 4-12 row: lines (has {len(t["rows"])})')
        if len(t['sets']) != 5: errs.append(f'{t["id"]}: needs exactly 5 @set blocks (has {len(t["sets"])})')
        for s in t['sets']:
            if len(s['q']) != 10: errs.append(f'{t["id"]} set "{s["t"]}": needs exactly 10 items (has {len(s["q"])})')
            kinds = {q['k'] for q in s['q']}
            if len(kinds) < 3: errs.append(f'{t["id"]} set "{s["t"]}": use at least 3 different item kinds')
        total = sum(len(s['q']) for s in t['sets'])
        t['total'] = total
    return topics, errs

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == '--check':
        bad = 0
        for p in sys.argv[2:]:
            ts, es = parse(p)
            for e in es: print('ERROR', e)
            bad += len(es)
            for t in ts:
                print(f'{t["id"]}: {t.get("t")} - {t["total"]} questions')
                lens = []
                for st in t['sets']:
                    ws = [len((q.get('s') or q.get('de') or q.get('q','') + ' ' + q.get('a','')).replace('_', 'X').split()) for q in st['q'] if q['k'] in ('gap', 'tg', 'build', 'role', 'reply')]
                    lens.append(round(sum(ws) / max(1, len(ws)), 1))
                print('   average words per set:', ' -> '.join(map(str, lens)))
        print('OK' if not bad else f'{bad} problems')
        sys.exit(1 if bad else 0)
    all_t, all_e = [], []
    for p in sorted(glob.glob(os.path.join(here, '*.txt'))):
        ts, es = parse(p); all_t += ts; all_e += es
    for e in all_e: print('ERROR', e)
    if all_e: sys.exit(1)
    all_t.sort(key=lambda t: (t['lv'], int(t['n'])))
    js = 'const TOPICS=' + json.dumps(all_t, ensure_ascii=False, separators=(',', ':')) + ';'
    open(os.path.join(here, '..', 'topics.js'), 'w', encoding='utf-8').write(js)
    print(f'wrote {len(all_t)} topics, {sum(t["total"] for t in all_t)} questions')
