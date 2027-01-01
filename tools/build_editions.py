#!/usr/bin/env python3
"""يولّد كل نسخ صفحة المسبحة من الأصل `index.html` (جامع عبد الرحمن بن عوف):

  index.html                      الأصل (يُعدَّل هو وحده)
  docs/index.html                 ابن عوف على Pages            (نسخة مطابقة)
  app/src/main/assets/index.html  ابن عوف في تطبيق أندرويد    (نسخة مطابقة)
  docs/<slug>/*                   كل مسجد إضافي (EXTRA) على Pages، مثل docs/zubair/
  app/src/<slug>/assets/index.html كل مسجد إضافي في تطبيق أندرويد (-PEDITION=<slug>)

تشغيل:  python3 tools/build_editions.py          (يكتب الملفات)
        python3 tools/build_editions.py --check   (يفشل إن اختلف ملف عن المولَّد؛ لـCI)
الفرق بين النسختين: اسم المسجد، ومعرّفه الذي يرسله لسيرفر الدليل (p_mosque)، وبادئة localStorage، وروابط الصفحة.
الأسماء والتنافس الأسبوعي لكل مسجد، والعدّاد العام واحد (انظر README)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AWF_NAME = 'جامع عبد الرحمن بن عوف'
PAGES = 'https://aposamir.github.io/ibn-awf-Tasbih/'

# كل مسجد إضافي سطر هنا (والصف المقابل في tasbih.mosques على السيرفر، وإدخاله في EDITIONS بـapp/build.gradle)
# id: معرّف المسجد في السيرفر | slug: مجلد الصفحة واسم -PEDITION | name: اسم المسجد | prefix: بادئة localStorage
EXTRA = [
    {'id': 'zub', 'slug': 'zubair', 'name': 'جامع الزبير بن العوام', 'prefix': 'zub_', 'short': 'مسبحة الزبير بن العوام'},
]


def must_replace(text, old, new, count=1, where=''):
    n = text.count(old)
    if n != count:
        sys.exit(f'build_editions: وجدتُ {n} مرة بدل {count} لـ «{old[:60]}» {where}')
    return text.replace(old, new)


def edition_index(src, e):
    s = src
    s = must_replace(s, "const MOSQUE_ID = 'awf';", f"const MOSQUE_ID = '{e['id']}';", where='index')
    s = must_replace(s, f"const MOSQUE_NAME = '{AWF_NAME}';", f"const MOSQUE_NAME = '{e['name']}';", where='index')
    s = must_replace(s, "const EDITION_KP = '';", f"const EDITION_KP = '{e['prefix']}';", where='index')
    s = must_replace(s, f'<meta property="og:url" content="{PAGES}">', f'<meta property="og:url" content="{PAGES}{e["slug"]}/">')
    s = must_replace(s, f'<link rel="canonical" href="{PAGES}">', f'<link rel="canonical" href="{PAGES}{e["slug"]}/">')
    # صندوق التطبيق في آخر الصفحة: ملفات المسجد نفسه واسمه
    s = must_replace(s, f'{PAGES}download/ibn-awf-Tasbih.', f'{PAGES}{e["slug"]}/download/{e["slug"]}-Tasbih.', 2, 'apk')
    s = must_replace(s, f'في قائمة {AWF_NAME}،', f'في قائمة {e["name"]}،', where='apk')
    # العنوان عام لكل المساجد («المسبحة المليارية في الصلاة على خير البرية»)؛ اسم المسجد يظهر تحت العنوان من MOSQUE_NAME وحده
    return s


def edition_share(src, e):
    s = must_replace(src, f'{PAGES}share.html', f'{PAGES}{e["slug"]}/share.html', 2, 'share')
    return s


def edition_manifest(src, e):
    return src   # الاسم عام لكل المساجد


def edition_download(src, e):
    f = f"{e['slug']}-Tasbih"
    s = must_replace(src, 'تحميل تطبيق ابن عوف', f"تحميل تطبيق {e['short']}", where='download')
    s = must_replace(s, '<h1>تطبيق ابن عوف</h1>', f"<h1>{e['name'].replace('جامع ', 'مسبحة جامع ')}</h1>", where='download')
    return s.replace('ibn-awf-Tasbih.apk', f + '.apk').replace('ibn-awf-Tasbih.zip', f + '.zip')


def outputs():
    idx = (ROOT / 'index.html').read_text(encoding='utf-8')
    docs = ROOT / 'docs'
    out = {'docs/index.html': idx, 'app/src/main/assets/index.html': idx}
    for e in EXTRA:
        z = 'docs/' + e['slug']
        out[z + '/index.html'] = edition_index(idx, e)
        out[f"app/src/{e['slug']}/assets/index.html"] = edition_index(idx, e)
        out[z + '/share.html'] = edition_share((docs / 'share.html').read_text(encoding='utf-8'), e)
        out[z + '/manifest.json'] = edition_manifest((docs / 'manifest.json').read_text(encoding='utf-8'), e)
        out[z + '/download/index.html'] = edition_download((docs / 'download' / 'index.html').read_text(encoding='utf-8'), e)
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
    for e in EXTRA:
        zicon = ROOT / 'docs' / e['slug'] / 'icon-180.png'
        if not zicon.exists() or zicon.read_bytes() != icon.read_bytes():
            if check:
                bad.append(f"docs/{e['slug']}/icon-180.png")
            else:
                zicon.parent.mkdir(parents=True, exist_ok=True)
                zicon.write_bytes(icon.read_bytes())
                print('كُتب', zicon.relative_to(ROOT))
    if bad:
        sys.exit('ملفات لا تطابق المولَّد (شغّل python3 tools/build_editions.py): ' + ', '.join(bad))
    print('كل النسخ مطابقة' if check else 'تم')


main()
