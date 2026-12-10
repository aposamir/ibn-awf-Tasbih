#!/usr/bin/env python3
"""يولّد كل نسخ صفحة المسبحة من الأصل `index.html` (جامع عبد الرحمن بن عوف):

  index.html                      الأصل (يُعدَّل هو وحده)
  docs/index.html                 ابن عوف على Pages            (نسخة مطابقة)
  app/src/main/assets/index.html  ابن عوف في تطبيق أندرويد    (نسخة مطابقة)
  docs/zubair/*                   جامع الزبير بن العوام على Pages
  app/src/zubair/assets/index.html الزبير في تطبيق أندرويد (-PEDITION=zubair)

تشغيل:  python3 tools/build_editions.py          (يكتب الملفات)
        python3 tools/build_editions.py --check   (يفشل إن اختلف ملف عن المولَّد؛ لـCI)
الفرق بين النسختين: اسم المسجد، ومعرّفه الذي يرسله لسيرفر الدليل (p_mosque)، وبادئة localStorage، وروابط الصفحة.
الأسماء والتنافس الأسبوعي لكل مسجد، والعدّاد العام واحد (انظر README)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AWF_NAME = 'جامع عبد الرحمن بن عوف'
ZUB_NAME = 'جامع الزبير بن العوام'
PAGES = 'https://aposamir.github.io/ibn-awf-Tasbih/'


def must_replace(text, old, new, count=1, where=''):
    n = text.count(old)
    if n != count:
        sys.exit(f'build_editions: وجدتُ {n} مرة بدل {count} لـ «{old[:60]}» {where}')
    return text.replace(old, new)


def zubair_index(src):
    s = src
    s = must_replace(s, "const MOSQUE_ID = 'awf';", "const MOSQUE_ID = 'zub';", where='index')
    s = must_replace(s, f"const MOSQUE_NAME = '{AWF_NAME}';", f"const MOSQUE_NAME = '{ZUB_NAME}';", where='index')
    s = must_replace(s, "const KP = '';", "const KP = 'zub_';", where='index')
    s = must_replace(s, f'<meta property="og:url" content="{PAGES}">', f'<meta property="og:url" content="{PAGES}zubair/">')
    s = must_replace(s, f'<link rel="canonical" href="{PAGES}">', f'<link rel="canonical" href="{PAGES}zubair/">')
    # اسم المسجد في العنوان والبطاقة والرأس (ما عدا سطر MOSQUE_NAME الذي بدّلناه قبل قليل)
    left = s.count(AWF_NAME)
    s = s.replace(AWF_NAME, ZUB_NAME)
    if left < 4:
        sys.exit('build_editions: اسم المسجد أقل مما توقعت في index.html')
    return s


def zubair_share(src):
    s = src.replace(AWF_NAME, ZUB_NAME)
    s = must_replace(s, f'{PAGES}share.html', f'{PAGES}zubair/share.html', 2, 'share')
    return s


def zubair_manifest(src):
    return must_replace(src, AWF_NAME, ZUB_NAME, where='manifest')


def zubair_download(src):
    s = must_replace(src, 'تحميل تطبيق ابن عوف', 'تحميل تطبيق مسبحة الزبير بن العوام', where='download')
    s = must_replace(s, '<h1>تطبيق ابن عوف</h1>', '<h1>مسبحة جامع الزبير بن العوام</h1>', where='download')
    s = s.replace('ibn-awf-Tasbih.apk', 'zubair-Tasbih.apk').replace('ibn-awf-Tasbih.zip', 'zubair-Tasbih.zip')
    s = must_replace(s, 'https://github.com/aposamir/ibn-awf-Tasbih/releases/download/latest/zubair-Tasbih.zip',
                     'https://github.com/aposamir/ibn-awf-Tasbih/releases/download/latest/zubair-Tasbih.zip', where='download')
    return s


def outputs():
    idx = (ROOT / 'index.html').read_text(encoding='utf-8')
    docs = ROOT / 'docs'
    z = docs / 'zubair'
    out = {
        'docs/index.html': idx,
        'app/src/main/assets/index.html': idx,
        'docs/zubair/index.html': zubair_index(idx),
        'app/src/zubair/assets/index.html': zubair_index(idx),
        'docs/zubair/share.html': zubair_share((docs / 'share.html').read_text(encoding='utf-8')),
        'docs/zubair/manifest.json': zubair_manifest((docs / 'manifest.json').read_text(encoding='utf-8')),
        'docs/zubair/download/index.html': zubair_download((docs / 'download' / 'index.html').read_text(encoding='utf-8')),
    }
    return out


def main():
    check = '--check' in sys.argv
    bad = []
    for rel, text in outputs().items():
        p = ROOT / rel
        cur = p.read_text(encoding='utf-8') if p.exists() else None
        if cur == text:
            continue
        if check:
            bad.append(rel)
            continue
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding='utf-8')
        print('كُتب', rel)
    icon = ROOT / 'docs' / 'icon-180.png'
    zicon = ROOT / 'docs' / 'zubair' / 'icon-180.png'
    if not zicon.exists() or zicon.read_bytes() != icon.read_bytes():
        if check:
            bad.append('docs/zubair/icon-180.png')
        else:
            zicon.parent.mkdir(parents=True, exist_ok=True)
            zicon.write_bytes(icon.read_bytes())
            print('كُتب docs/zubair/icon-180.png')
    if bad:
        sys.exit('ملفات لا تطابق المولَّد (شغّل python3 tools/build_editions.py): ' + ', '.join(bad))
    print('كل النسخ مطابقة' if check else 'تم')


main()
