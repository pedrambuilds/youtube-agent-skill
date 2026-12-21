#!/usr/bin/env python3
"""kocheck.py - 한국어 채널용 제목 점검과 AI 티 점검.

  python3 kocheck.py formulas                 한국어 제목 공식 목록
  python3 kocheck.py title titles.txt         제목 점검 (한 줄에 하나, - 는 표준입력, 또는 "제목 하나")
  python3 kocheck.py score draft.txt          AI 티 점수와 걸린 표현
  python3 kocheck.py clean draft.txt -o out.txt   자동으로 고칠 수 있는 것만 고치고, 나머지는 알려 줌

제목: 유튜브는 100자를 넘거나 < > 가 든 제목을 받지 않습니다. 휴대폰은 한 줄 폭이 좁아
한글 제목은 대략 30자 안팎(폭 60 정도, 한글 2·영문 1로 셈)부터 뒤가 잘립니다.
글: 금지어(banned), 상투어, 번역투, 숨은 문자, 줄표, 같은 어미 반복, 존댓말·반말 섞임을 봅니다.
목록은 words-ko.json, 공식은 titles-ko.json 에 있습니다. 순수 Python 3, 아무 데도 보내지 않습니다.
"""
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
LIMIT = 100      # 유튜브 제목 최대 글자 수
PHONE = 60       # 휴대폰에서 잘리기 시작하는 폭 (한글 2, 영문·숫자 1)
HIDDEN = re.compile('[\u200b\u200c\u200d\u2060\ufeff\u00ad\u202a-\u202e]')
DASH = re.compile(r'\s*[\u2014\u2013]\s*')
BAIT = ['충격', '경악', '소름', '미쳤다', '역대급', '레전드', '실화', '대박', '발칵']


def load(name):
    with open(os.path.join(HERE, name), encoding='utf-8') as f:
        return json.load(f)


def width(s):
    return sum(2 if unicodedata.east_asian_width(c) in 'WF' else 1 for c in s)


def cut_at(s, w):
    out, n = '', 0
    for c in s:
        n += width(c)
        if n > w:
            break
        out += c
    return out


def read_lines(args):
    if len(args) == 1 and args[0] == '-':
        return [l.rstrip('\n') for l in sys.stdin if l.strip()]
    if len(args) == 1 and os.path.isfile(args[0]):
        with open(args[0], encoding='utf-8') as f:
            return [l.rstrip('\n') for l in f if l.strip()]
    return [' '.join(args)]


def read_text(path):
    if path == '-':
        return sys.stdin.read()
    with open(path, encoding='utf-8') as f:
        return f.read()


# ---------- 제목 ----------

def check_title(t, words):
    ok, notes = True, []
    n, w = len(t), width(t)
    if n == 0:
        return False, ['비어 있음']
    if n > LIMIT:
        ok = False
        notes.append(f'{n}자: 유튜브는 {LIMIT}자까지만 받습니다')
    elif w > PHONE:
        notes.append(f'폭 {w}: 휴대폰에서 "{cut_at(t, PHONE - 3).rstrip()}..." 까지만 보입니다. 핵심어를 앞으로')
    if '<' in t or '>' in t:
        ok = False
        notes.append('제목에 < > 는 못 씁니다')
    for b in words.get('banned', []):
        if b in t:
            ok = False
            notes.append(f'금지어 "{b}"')
    bait = [b for b in BAIT if b in t]
    if bait:
        notes.append(f'낚시처럼 보이는 말: {", ".join(bait)} (영상이 정말 그 정도인지 확인)')
    if re.search(r'[!?！？]{2,}', t):
        notes.append('! ? 반복')
    if len(re.findall(r'[\[\]【】()「」]', t)) > 2:
        notes.append('괄호가 많아 지저분해 보입니다')
    emoji = [c for c in t if unicodedata.category(c) == 'So']
    if len(emoji) > 1:
        notes.append(f'이모지 {len(emoji)}개: 하나면 충분합니다')
    if t != t.strip() or '  ' in t:
        notes.append('앞뒤 공백 또는 띄어쓰기 두 칸')
    if t.rstrip().endswith('.'):
        notes.append('제목 끝 마침표는 빼는 편이 좋습니다')
    if re.search(r'[A-Za-z]', t) and len(re.findall(r'[A-Za-z]+', t)) > 3:
        notes.append('영어 단어가 많습니다: 한국 시청자 검색어로 바꿀 수 있는지 확인')
    return ok, notes


def cmd_title(args):
    words = load('words-ko.json')
    titles = read_lines(args)
    seen, bad = set(), 0
    for i, t in enumerate(titles, 1):
        ok, notes = check_title(t, words)
        if t in seen:
            notes.append('같은 제목이 이미 있습니다')
        seen.add(t)
        mark = 'ok' if ok and not notes else ('--' if ok else 'XX')
        bad += 0 if ok else 1
        print(f'{mark} {i:>2}. {t}  ({len(t)}자, 폭 {width(t)})')
        for n in notes:
            print(f'       - {n}')
    return 1 if bad else 0


def cmd_formulas(_):
    for f in load('titles-ko.json'):
        print(f'{f["id"]:>2}. {f["name"]}: {f["pattern"]}')
        print(f'    예) {f["example"]}')
        print(f'    언제: {f["use"]}')
    return 0


# ---------- 글 ----------

def sentences(text):
    return [s.strip() for s in re.split(r'(?<=[.!?。])\s+|\n+', text) if s.strip()]


def ending(s):
    s = re.sub(r'[.!?。~…"\')\]]+$', '', HIDDEN.sub('', s).strip())
    if s.endswith(('습니다', '니다')):
        return '니다'
    if re.search(r'(요|죠|세요)$', s):
        return '요'
    if re.search(r'(다|함|음|임|냐|지|네|어|야|게|자)$', s):
        return '반말'
    return ''


def findings(text, words):
    f = {'banned': [], 'swap': [], 'suggest': [], 'cut': [], 'watch': [], 'other': []}
    for b in words.get('banned', []):
        c = text.count(b)
        if c:
            f['banned'].append((b, c))
    for k in ('swap', 'suggest'):
        for a, b in words.get(k, {}).items():
            c = text.count(a)
            if c:
                f[k].append((f'{a} → {b}', c))
    for a in words.get('cut', []):
        c = text.count(a)
        if c:
            f['cut'].append((a.strip(), c))
    for a in words.get('watch', []):
        c = text.count(a)
        if c:
            f['watch'].append((a, c))
    h = len(HIDDEN.findall(text))
    if h:
        f['other'].append((f'숨은 문자 {h}개 (AI 글에 자주 섞임)', h))
    d = len(DASH.findall(text))
    if d:
        f['other'].append((f'줄표(—) {d}개: 한국어 말글에선 어색합니다', d))
    sents = sentences(text)
    ends = [ending(s) for s in sents]
    run, last, worst = 0, None, 0
    for e in ends:
        run = run + 1 if e and e == last else 1
        last = e
        worst = max(worst, run)
    if worst >= 4:
        f['other'].append((f'같은 어미가 {worst}문장 연속: 리듬이 기계적입니다', 1))
    kinds = {e for e in ends if e}
    if '반말' in kinds and kinds & {'니다', '요'}:
        nb = ends.count('반말')
        if 0 < nb < len(sents) * 0.5:
            f['other'].append((f'존댓말 글에 반말 어미 {nb}문장이 섞임: 채널 말투로 통일', 1))
    if sents:
        long = [s for s in sents if len(s) > 80]
        if len(long) > max(1, len(sents) // 5):
            f['other'].append((f'80자 넘는 긴 문장 {len(long)}개: 말로 읽기 힘듭니다', 1))
    return f, len(sents)


def score_of(f, chars):
    hits = sum(c for k in ('swap', 'suggest', 'cut', 'watch') for _, c in f[k])
    hits += sum(c for _, c in f['other'])
    density = hits / max(chars / 500, 1)   # 500자당 걸린 수
    s = max(0, round(100 - density * 12 - 40 * bool(f['banned'])))
    return s, density


def report(text, words, label='', to=None):
    to = to or sys.stdout
    f, n = findings(text, words)
    s, dens = score_of(f, len(text))
    print(f'{label}점수 {s}/100  (글자 {len(text)}, 문장 {n}, 500자당 AI 티 {dens:.1f})', file=to)
    names = {'banned': '금지어 (통과 불가)', 'swap': '자동으로 바꿀 수 있음', 'suggest': '문맥 보고 직접 바꾸기',
             'cut': '빼도 되는 군말', 'watch': '상투어', 'other': '그 밖'}
    for k, title in names.items():
        if f[k]:
            print(f'  [{title}]', file=to)
            for a, c in f[k]:
                print(f'    {a}' + (f'  x{c}' if c > 1 and k != 'other' else ''), file=to)
    return 1 if f['banned'] else 0


def clean(text, words):
    t = HIDDEN.sub('', text)
    t = DASH.sub(', ', t)
    for a in words.get('cut', []):
        t = t.replace(a, '')
    for a, b in words.get('swap', {}).items():
        t = t.replace(a, b)
    t = re.sub(r'[ \t]{2,}', ' ', t)
    t = re.sub(r' +([,.!?])', r'\1', t)
    return t


def cmd_score(args):
    words = load('words-ko.json')
    rc = 0
    for p in args:
        rc |= report(read_text(p), words, f'{p}: ' if len(args) > 1 else '')
    return rc


def cmd_clean(args):
    words = load('words-ko.json')
    out = None
    if '-o' in args:
        i = args.index('-o')
        out = args[i + 1]
        args = args[:i] + args[i + 2:]
    src = read_text(args[0])
    new = clean(src, words)
    if out:
        with open(out, 'w', encoding='utf-8') as f:
            f.write(new)
    else:
        sys.stdout.write(new)
    to = sys.stdout if out else sys.stderr
    report(src, words, '고치기 전 ', to)
    rc = report(new, words, '고친 뒤 ', to)
    return rc


def main(argv):
    cmds = {'formulas': cmd_formulas, 'title': cmd_title, 'score': cmd_score, 'clean': cmd_clean}
    if not argv or argv[0] not in cmds or (argv[0] != 'formulas' and len(argv) < 2):
        print(__doc__)
        return 2
    return cmds[argv[0]](argv[1:])


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
