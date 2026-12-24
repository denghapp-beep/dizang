"""內容或 HTML 有新增文字時重跑：python tools/subset_font.py
需要：pip install fonttools brotli
讀取 assets/serif.otf（完整字型，保留不刪），輸出只含網站用字的 assets/serif.woff2。
這個字型只給繁中、英文、越南文；簡體、日文、韓文在 style.css 指定系統明體，用字不必收。"""
import glob, os, re, subprocess, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(root)

# 會用到這個字型的檔案。新增頁面或文字檔時加在這裡。
SOURCES = ['index.html', 'fusion/index.html', 'fusion/reader.html', 'fusion/zangjing.html', 'fusion/zhai.html', 'fusion/contact.html',
           'assets/data.js', 'assets/data_en.js', 'assets/data_vi.js', 'assets/i18n.js', 'assets/i18n_vi.js', 'assets/verses.js',
           'assets/app.js', 'assets/music.js', 'assets/counter.js', 'assets/contact.js', 'assets/zangjing.js',
           'assets/zhai.js', 'assets/zhai-page.js', 'assets/zhai-notice.js', 'assets/style.css', 'tools/build_static.py']
# 只留排版會用到的字型功能（連字、字距、標點、直排），省下其餘替代字形。
FEATURES = 'kern,liga,mark,mkmk,ccmp,vert,vrt2,halt,vhal,chws,vchw,palt,vpal,vkrn'

read = lambda f: open(f, encoding='utf-8').read()
chars = set(chr(c) for c in range(0x20, 0x7f))
chars |= set('，。、；：？！「」『』（）《》〈〉—…·・　一二三四五六七八九十百')
for f in SOURCES + glob.glob('gold/*.html') + glob.glob('paper/*.html') + glob.glob('mountain/*.html'):
    chars |= set(read(f))
# 藏經閣的經名、品名、譯者（經文本身用 assets/fonts/ 的經文字型，不在此處理）
for f in glob.glob('assets/sutras/*.js'):
    if 'zhuyin' not in f:
        chars |= set(''.join(re.findall(r'"?(?:title|translator|juanLabel)"?\s*:\s*"([^"]*)"', read(f))))
text = ''.join(sorted(c for c in chars if c.isprintable()))
with open('tools/_chars.txt', 'w', encoding='utf-8') as fh:
    fh.write(text)
subprocess.run([sys.executable, '-m', 'fontTools.subset', 'assets/serif.otf',
                '--text-file=tools/_chars.txt', '--flavor=woff2',
                '--output-file=assets/serif.woff2', f'--layout-features={FEATURES}',
                '--no-hinting', '--desubroutinize'], check=True)
os.remove('tools/_chars.txt')
print('assets/serif.woff2', os.path.getsize('assets/serif.woff2'), 'bytes,', len(text), 'chars')
