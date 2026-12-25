"""建置：src/words/*.txt + src/template.html -> index.html；src/sw.template.js -> sw.js
用法：python3 src/build.py   （不需要安裝任何套件）
題庫格式見 src/words/README.txt。會檢查：每張卡 6–15 句、每句剛好一個 [答案]、每段漢字都有《讀音》、干擾項都有讀音和中文。"""
import json, re, sys, os, datetime
from collections import Counter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'src')
KANJI = '一-龯々〆'
RUBY = re.compile(rf'([{KANJI}]+)《\*?([ぁ-ゖァ-ヺー]+)》')
KANA = re.compile(r'[ぁ-ゖァ-ヺー]+')
plain = lambda s: re.sub(r'《.*?》|[\[\]]', '', s)          # 去掉讀音和 [ ]
LV = (5, 4, 3, 2, 1)                                      # JLPT N5–N1

def parse(wdir):
    tags, words, gloss, errs, seen, group = [], [], {}, [], {}, ''
    for line in open(os.path.join(wdir, '_tags.txt'), encoding='utf-8'):
        line = line.strip()
        if line.startswith('='):
            group = line[1:].strip()
        elif line and not line.startswith('#'):
            k, n = line.split('|'); tags.append({'k': k, 'n': n, 'g': group})
    keys = {t['k'] for t in tags}
    for f in os.listdir(wdir):
        if f.endswith('.txt') and not f.startswith('_') and f != 'README.txt' and f[:-4] not in keys:
            errs.append(f'{f}: 不在 _tags.txt 的主題清單裡')
    for fname, tag in [('_gloss.txt', None)] + [(t['k'] + '.txt', t['k']) for t in tags]:
        path = os.path.join(wdir, fname)
        if not os.path.exists(path):
            continue
        cur, order = None, 0
        for ln, raw in enumerate(open(path, encoding='utf-8'), 1):
            line, where = raw.rstrip('\n'), f'{fname}:{ln}'
            if not line.strip() or line.startswith('#'):
                continue
            if line[0] in '!@':
                f = line[1:].split('|')
                if len(f) not in ((4,) if line[0] == '!' else (5, 6)):
                    errs.append(f'{where}: 欄位數不對'); cur = None; continue
                w, r, pos, zh = f[:4]
                if not KANA.fullmatch(r): errs.append(f'{where}: 讀音只能是假名：{r}')
                if line[0] == '!':
                    if w in gloss: errs.append(f'{where}: {w} 重複')
                    gloss.setdefault(w, []).append({'r': r, 'p': pos, 'z': zh}); continue
                extra = [x.strip() for x in f[5].split(',') if x.strip()] if len(f) == 6 else []
                errs += [f'{where}: 主題代號 {x} 不存在' for x in extra if x not in keys]
                sn = 0
                if '#' in w:
                    w, sn = w.split('#'); sn = int(sn)
                cid = w + (f'-{sn}' if sn else '')
                if cid in seen:
                    errs.append(f'{where}: {cid} 已經在 {seen[cid]} 定義過'); cur = None; continue
                seen[cid] = where; order += 1
                if int(f[4]) not in LV: errs.append(f'{where}: 級數要寫 5–1')
                cur = {'id': cid, 'w': w, 'r': r, 'sn': sn, 'p': pos, 'z': zh, 'lv': int(f[4]), 'o': order, 't': [tag] + extra, 's': []}
                words.append(cur); gloss.setdefault(w, []).append({'r': r, 'p': pos, 'z': zh}); continue
            if cur is None:
                errs.append(f'{where}: 句子前面沒有卡片'); continue
            parts = line.split('|')
            if len(parts) != 3:
                errs.append(f'{where}: 句子欄位數不對'); continue
            ja, zh, ds = parts
            if len(re.findall(r'\[([^\]]+)\]', ja)) != 1 or ja.count('[') != 1:
                errs.append(f'{where}: 需要剛好一個 [答案]：{ja}'); continue
            rest = RUBY.sub('', ja)
            if re.search(f'[{KANJI}《》]', rest):
                errs.append(f'{where}: 有漢字沒標讀音，或《》格式不對：{ja}')
            d = [x.strip() for x in ds.split(';')]
            if len(d) != 2 or cur['w'] in d or d[0] == d[1]:
                errs.append(f'{where}: 干擾項有問題 {d}')
            cur['s'].append({'e': ja, 'z': zh, 'd': d})
    first = {}
    for w in words:
        if not 6 <= len(w['s']) <= 15:
            errs.append(f"{w['id']}: {len(w['s'])} 句（需要 6–15）")
        if len(gloss[w['w']]) > 1 and not w['sn']:
            errs.append(f"{w['id']}: 這個字有多個意思，卡片要寫成 #1、#2")
        if len({d for s in w['s'] for d in s['d']}) < 4:
            errs.append(f"{w['id']}: 干擾項至少要用 4 個不同的字")
        for s in w['s']:
            k = plain(s['e'])
            if k in first: errs.append(f"{w['id']}: 句子和 {first[k]} 重複：{k}")
            first.setdefault(k, w['id'])
            rs = [w['r']]
            for d in s['d']:
                if d not in gloss: errs.append(f"{w['id']}: 干擾項 '{d}' 沒有讀音和中文（在 _gloss.txt 用 ! 行補上）")
                else: rs.append(gloss[d][0]['r'])
            if len(set(rs)) != len(rs): errs.append(f"{w['id']}: 選項的假名相同 {rs}：{k}")
    return tags, words, gloss, errs

# 同一個干擾項在一個主題檔裡最多佔 5%；看太多次，不懂答案也能用刪去法猜
def overused(words):
    for t in dict.fromkeys(w['t'][0] for w in words):
        c = Counter(d for w in words if w['t'][0] == t for s in w['s'] for d in s['d'])
        top = int(sum(c.values()) * .05)
        bad = [f'{d} {v}' for d, v in c.most_common() if v > top]
        if bad: yield f"⚠ {t}.txt 干擾項重複太多（每個最多 {top} 次）：{'、'.join(bad)}"

if __name__ == '__main__':
    tags, words, gloss, errs = parse(os.path.join(SRC, 'words'))
    if errs:
        print('\n'.join(errs)); sys.exit(1)
    build = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y%m%d-%H%M')
    data = json.dumps({'tags': tags, 'words': words, 'gloss': gloss}, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    for src, out in (('template.html', 'index.html'), ('sw.template.js', 'sw.js')):
        s = open(os.path.join(SRC, src), encoding='utf-8').read().replace('/*DATA*/', data).replace('/*BUILD*/', build)
        open(os.path.join(ROOT, out), 'w', encoding='utf-8').write(s)
    print('build', build, '|', len(words), '張卡', sum(len(w['s']) for w in words), '句', dict(Counter(t for w in words for t in w['t'])))
    print('級數', '、'.join(f"N{n} {sum(w['lv'] == n for w in words)}" for n in LV))
    print('\n'.join(overused(words)))
