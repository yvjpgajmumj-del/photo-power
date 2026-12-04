# OG画像の部品（背景・ランク帯・下の一文・数字）を作り、JSONにまとめる
import json, zlib, base64, sys
from PIL import Image, ImageDraw, ImageFont
W, H = 1200, 630
BG = (10, 20, 32)
CH = '/home/claude/fonts/fs/package/files/chakra-petch-latin-700-normal.woff'
CJK = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
def cjk(size, fam):
    for i in range(12):
        try:
            f = ImageFont.truetype(CJK, size, index=i)
            if fam in f.getname()[0]: return f
        except OSError: break
    raise SystemExit('font ' + fam)
FAM = {'ja': 'JP', 'en': 'JP', 'zh': 'SC', 'ko': 'KR'}
RANKS = [('D', '#7b8d99'), ('C', '#9fb3c2'), ('B', '#5fb8ff'), ('A', '#5fd3c4'), ('S', '#ffd24a'), ('SS', '#ffb13d'), ('SSS', '#ff5fa2'), ('OMEGA', '#f7e27a')]
NICK = {'D': ['雑魚', 'Small Fry', '杂鱼', '잡몹'], 'C': ['雑魚界のボス', 'Boss of the Small Fry', '杂鱼之王', '잡몹계의 보스'], 'B': ['一般人', 'Ordinary', '普通人', '일반인'], 'A': ['町内最強', 'Strongest in Town', '街区最强', '동네 최강'],
        'S': ['市内最強', 'Strongest in the City', '全市最强', '시내 최강'], 'SS': ['国内最強', 'Strongest in the Nation', '全国最强', '국내 최강'], 'SSS': ['世界最強', 'Strongest in the World', '世界最强', '세계 최강'], 'OMEGA': ['測定不能', 'Off the Charts', '无法测量', '측정 불가']}
FOOT = {'ja': 'この写真を、超えられるか？', 'en': 'Can your photo beat this?', 'zh': '你的照片能超越它吗？', 'ko': '당신의 사진은 이길 수 있을까?'}
LANGS = ['ja', 'en', 'zh', 'ko']
NUM_Y, NUM_H = 178, 170      # 数字の帯
RANK_Y, RANK_H = 372, 96     # ランクの帯
FOOT_Y, FOOT_H = 492, 76     # 下の一文の帯
hexc = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

def base():
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    d.rounded_rectangle((22, 22, W - 23, H - 23), 26, outline=(36, 66, 87), width=3)
    cy = (95, 211, 196)
    for (x, y, sx, sy) in [(22, 22, 1, 1), (W - 23, 22, -1, 1), (22, H - 23, 1, -1), (W - 23, H - 23, -1, -1)]:
        d.line((x + sx * 8, y + sy * 70, x + sx * 8, y + sy * 8, x + sx * 70, y + sy * 8), fill=cy, width=6, joint='curve')
    f = ImageFont.truetype(CH, 40); d.text((70, 52), 'PHOTO POWER', font=f, fill=cy)
    f2 = ImageFont.truetype(CH, 26); s = 'SCAN RESULT'; d.text((W - 70 - d.textlength(s, font=f2), 60), s, font=f2, fill=(143, 176, 191))
    f3 = ImageFont.truetype(CH, 34); s = 'P O W E R'; d.text(((W - d.textlength(s, font=f3)) / 2, 128), s, font=f3, fill=(143, 176, 191))
    d.rounded_rectangle((W / 2 - 260, 354, W / 2 + 260, 358), 2, fill=(36, 66, 87))
    return im

def strip(y, h, draw_fn):
    im = BASE.crop((0, y, W, y + h)); draw_fn(ImageDraw.Draw(im)); return im

def center_parts(d, parts, h):
    tw = sum(d.textlength(s, font=f) for s, f, c in parts)
    x = (W - tw) / 2
    for s, f, c in parts:
        bb = f.getbbox('Ag国')
        d.text((x, (h - (bb[3] - bb[1])) / 2 - bb[1]), s, font=f, fill=c); x += d.textlength(s, font=f)

pieces = {}
BASE = pieces['base'] = base()
for li, lg in enumerate(LANGS):
    for rk, col in RANKS:
        c = hexc(col); fr = ImageFont.truetype(CH, 66); fn = cjk(50, FAM[lg]) if lg != 'en' else ImageFont.truetype(CH, 50)
        nk = NICK[rk][li]
        pieces[f'r_{lg}_{rk}'] = strip(RANK_Y, RANK_H, lambda d: center_parts(d, [('RANK ' + rk, fr, c), ('  ' + nk, fn, (234, 247, 251))], RANK_H))
    ff = cjk(44, FAM[lg]) if lg != 'en' else ImageFont.truetype(CH, 48)
    pieces[f'f_{lg}'] = strip(FOOT_Y, FOOT_H, lambda d: center_parts(d, [(FOOT[lg], ff, (234, 247, 251))], FOOT_H))
fd = ImageFont.truetype(CH, 168)
bb = fd.getbbox('0123456789')
for ch in '0123456789,':
    w = int(round(fd.getlength(ch))) + 6
    im = Image.new('RGB', (w, NUM_H), BG); d = ImageDraw.Draw(im)
    d.text((3, (NUM_H - (bb[3] - bb[1])) / 2 - bb[1]), ch, font=fd, fill=(159, 240, 230))
    pieces['d_' + ch] = im
# 全部の部品で共通のパレット（256色）を作る
tot_h = sum(p.height for p in pieces.values()); maxw = max(p.width for p in pieces.values())
sheet = Image.new('RGB', (maxw, tot_h), BG); y = 0
for p in pieces.values(): sheet.paste(p, (0, y)); y += p.height
pal_img = sheet.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
pal = pal_img.getpalette()[:768]
out = {'w': W, 'h': H, 'numY': NUM_Y, 'numH': NUM_H, 'rankY': RANK_Y, 'footY': FOOT_Y, 'pal': base64.b64encode(bytes(pal + [0] * (768 - len(pal)))).decode(), 'p': {}}
for k, p in pieces.items():
    q = p.quantize(palette=pal_img, dither=Image.Dither.NONE)
    out['p'][k] = [p.width, p.height, base64.b64encode(zlib.compress(q.tobytes(), 9)).decode()]
json.dump(out, open(sys.argv[1], 'w'), separators=(',', ':'))
# 確認用のサンプル
def sample(lg, rk, num):
    im = pieces['base'].copy()
    s = f'{num:,}'; ws = [pieces['d_' + c].width for c in s]; x = (W - sum(ws)) // 2
    for c in s: im.paste(pieces['d_' + c], (x, NUM_Y)); x += pieces['d_' + c].width
    im.paste(pieces[f'r_{lg}_{rk}'], (0, RANK_Y)); im.paste(pieces[f'f_{lg}'], (0, FOOT_Y)); return im
sample('ja', 'SS', 523000).save('/tmp/og_ja.png'); sample('en', 'OMEGA', 12345678).save('/tmp/og_en.png'); sample('ko', 'C', 7210).save('/tmp/og_ko.png'); sample('en', 'SSS', 99999999).save('/tmp/og_wide.png')
print(len(open(sys.argv[1]).read()))
