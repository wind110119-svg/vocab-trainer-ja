"""用辭典（UniDic）核對題庫的漢字讀音，列出和辭典不同的句子，再由人判斷哪邊對。
用法：pip install fugashi unidic-lite；python3 src/check_yomi.py [主題代號]
辭典也會斷錯，所以列出來的不一定是錯的（例如 辛い 會被念成 つらい）。"""
import os, re, sys
from fugashi import Tagger
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import parse, plain, RUBY, SRC
hira = lambda s: ''.join(chr(ord(c) - 96) if 'ァ' <= c <= 'ヶ' else c for c in s)
tag = Tagger()
# 辭典偏好的正式念法換成題庫用的一般念法
ALT = {'わたくし': 'わたし', 'あす': 'あした', 'にっぽんご': 'にほんご', 'にっぽんにん': 'にほんじん'}
def dic(s):
    s = hira(''.join((t.feature.kana or t.surface) if re.search('[一-龯々]', t.surface) else t.surface for t in tag(s)))
    for a, b in ALT.items(): s = s.replace(a, b)
    return s
_, words, gloss, errs = parse(os.path.join(SRC, 'words'))
only, n = sys.argv[1:], 0
for w, g in gloss.items():
    for x in g:
        if dic(w) != hira(x['r']): print(f"字　{w}：題庫 {x['r']}／辭典 {dic(w)}")
for w in words:
    if only and w['t'][0] not in only: continue
    for s in w['s']:
        n += 1
        mine = hira(re.sub(r'[\[\]]', '', RUBY.sub(r'\2', s['e'])))
        if mine != dic(plain(s['e'])): print(f"句　{w['id']}：{plain(s['e'])}\n　　題庫 {mine}\n　　辭典 {dic(plain(s['e']))}")
print('核對了', n, '句')
