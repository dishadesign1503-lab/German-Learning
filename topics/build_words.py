"""Build the German-English dictionary behind the "Wörter" margin.

Sources: woerter.dict (written by hand) + every word list on the site + every @words block.
Result:  {"L": [[lemma, English, new?], ...],   all words
          "F": {form: [index, ...]},            every form -> its word(s)
          "S": [[prefix, base index, index]],   separable verbs (ruft ... an)
          "P": [[phrase, index]]}               fixed phrases (zu Hause, es gibt)
"""
import os, re, json, glob

INSEP = ('be', 'ge', 'er', 'ver', 'ent', 'emp', 'zer', 'wieder', 'über', 'unter', 'miss')

def present(inf):
    st = inf[:-2] if inf.endswith('en') else inf[:-1]
    e = 'e' if re.search(r'([td]|[^lrhmnaeiouäöü][nm])$', st) else ''
    s2 = st + 't' if re.search(r'(s|ß|z|x)$', st) else st + e + 'st'
    return [inf, st + 'e', s2, st + e + 't', st]

def participle(inf):
    st = inf[:-2] if inf.endswith('en') else inf[:-1]
    e = 'e' if re.search(r'([td]|[^lrhmnaeiouäöü][nm])$', st) else ''
    ge = '' if inf.endswith('ieren') or inf.startswith(INSEP) and inf not in ('gehen', 'geben', 'gelten', 'erben', 'beten') else 'ge'
    return ge + st + e + 't'

def adj(a):
    st = a[:-1] if a.endswith('e') else a
    return [a] + [st + x for x in ('e', 'en', 'er', 'es', 'em', 'ere', 'eren', 'erer', 'eres')]

def load(here):
    from build_topics import parse
    L, F, S, P, idx = [], {}, [], [], {}
    old = set(open(os.path.join(here, 'alt_woerter.lst'), encoding='utf-8').read().split())
    def put(lemma, en, forms, phrase=False):
        if lemma in idx:
            i = idx[lemma]
        else:
            i = idx[lemma] = len(L); L.append([lemma, en])
        if phrase: P.append([lemma, i])
        else:
            for f in forms:
                b = F.setdefault(f, [])
                if i not in b: b.append(i)
        return i
    bare = lambda w: re.sub(r'^(der|die|das|sich) ', '', w)
    verbs = {}
    seps = []
    for raw in open(os.path.join(here, 'woerter.dict'), encoding='utf-8'):
        raw = raw.strip()
        if not raw or raw.startswith('#'): continue
        f = raw.split('|'); lem, en = f[0], f[1]; fs = f[2].split() if len(f) > 2 else []
        if '+' in lem: seps.append((lem, en)); continue
        b = bare(lem)
        if ' ' in b or lem.startswith('sich '): put(lem, en, [], True); continue
        out = [b]
        for x in fs:
            if x == '~': out += present(b) + [participle(b)]
            elif x == 'a': out += adj(b)
            else: out.append(x)
        if '~' in fs or en.startswith('to '):
            irregular_part = [x for x in fs if x.startswith('ge') and x.endswith('en')]
            verbs[b] = (list(dict.fromkeys(out)), irregular_part[-1] if irregular_part else participle(b))
        if b in ('heißen', 'lieben'): out.remove(b[:-2])   # heiß / lieb are adjectives
        put(lem, en, out)
    fixed = {'bringen': 'gebracht'}
    for lem, en in seps:
        pre, base = lem.split('+')
        fs, part = verbs[base]
        part = fixed.get(base, part)
        i = put(pre + base, en, [pre + x for x in fs] + [pre + part, pre + 'zu' + base])
        S.append([pre, idx[base], i])
    # word lists of the site itself + the new units
    voc = {}
    html = open(os.path.join(here, '..', 'index.html'), encoding='utf-8').read()
    html = html[:html.index('/*TOPICS-START*/')]
    for m in re.finditer(r"\['[^'\]]{1,12}','([^']+)','([^']+)'\]", html):
        if ' ' not in bare(m[1]): voc.setdefault(m[1], m[2])
    for p in sorted(glob.glob(os.path.join(here, '*.txt'))):
        for t in parse(p)[0]:
            for s in t['sets']:
                for w in s.get('v', []): voc.setdefault(w[1], w[2])
    for de, en in voc.items():
        b = bare(de)
        if not re.match(r'[A-Za-zÄÖÜäöüß\- ?!]+$', de): continue
        if de.startswith('die ') and b in F: continue   # plural of a word we already have
        if re.search(r'[A-ZÄÖÜ]', en[:1]) and re.match(r'(der|die|das) ', en): continue
        if de in idx or re.search(r'[.…:]', de): continue
        if ' ' in b:
            if len(b) > 5: put(de.rstrip('?!'), en, [], True)
        elif b in F and not de.startswith(('der ', 'die ', 'das ')): continue
        elif any(bare(L[i][0]) == b for i in F.get(b, [])): continue
        else:
            fs = [b]
            if b[0].islower() and en.startswith('to '): fs += present(b) + [participle(b)]
            elif b[0].islower(): fs += adj(b)
            put(de, en, fs)
    for k in range(len(L)):
        b = bare(L[k][0])
        mine = {f for f, ii in F.items() if k in ii} | {b}
        if ' ' in b: mine = set()
        if mine and not any(x in old or x.capitalize() in old for x in mine): L[k].append(1)
    F = {f: v for f, v in F.items() if f}
    return dict(L=L, F=F, S=S, P=P)

if __name__ == '__main__':
    d = load(os.path.dirname(os.path.abspath(__file__)))
    print(len(d['L']), 'words,', len(d['F']), 'forms,', sum(len(x) == 3 for x in d['L']), 'new')
