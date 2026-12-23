# -*- coding: utf-8 -*-
"""拼装说明书：设计说明书.md → 临时 HTML（KaTeX 预渲染）→ 内嵌 SVG → 打印 PDF。

HTML 与 KaTeX 资源放临时目录，构建完自动清理；示例目录只保留 PDF。
"""
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
while not os.path.exists(os.path.join(ROOT, "mdkit_paths.py")) and os.path.dirname(ROOT) != ROOT:
    ROOT = os.path.dirname(ROOT)
if not os.path.exists(os.path.join(ROOT, "mdkit_paths.py")):
    ROOT = os.environ.get("MDKIT_HOME", os.getcwd())
for _p in (ROOT, os.path.join(ROOT, "lib"), os.path.join(ROOT, "templates", "book")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import md2html  # noqa: E402

W = HERE

WRAP = {
    '@@FIG1@@': ('figs/fig1.svg',
                 '图 1　传动系统简图<br><span style="font-size:8.8pt">'
                 '1—电动机；2—V 带传动；3—一级圆柱齿轮减速器；4—弹性柱销联轴器；5—卷筒（工作机）</span>'),
    '@@FIG2@@': ('figs/fig2.svg', '图 2　高速轴（齿轮轴）结构草图'),
    '@@FIG3@@': ('figs/fig3.svg', '图 3　低速轴结构草图'),
}
BARE = {'@@FIG4A@@': 'figs/fig4a.svg', '@@FIG4B@@': 'figs/fig4b.svg'}

md_path = os.path.join(W, '设计说明书.md')
css = """<style>
.figwrap{margin:2.4mm 0 2.8mm;break-inside:avoid;text-align:center}
.figwrap svg{width:100%;height:auto;display:block}
.figcap{text-align:center;font-size:9.5pt;margin:1.2mm 0 0;break-before:avoid}
h1,h2,h3{break-after:avoid;page-break-after:avoid}
.tbl{break-inside:auto}
.tbl table tr{break-inside:avoid}
table.t19{table-layout:fixed;width:100%;font-size:8.6pt;line-height:1.35}
table.t19 th,table.t19 td{vertical-align:top;padding:1.0mm 1.2mm}
table.t19 td svg{width:100%;height:auto;display:block}
table.t19 th,table.t19 td{text-align:left}
table.t19 td:nth-child(3){text-align:left}
table.t19 .katex{text-align:left}
.toc p{margin:2.2mm 0;text-indent:0;font-size:11pt}
</style>"""

with tempfile.TemporaryDirectory(prefix='reducer-build-') as td:
    html_path = os.path.join(td, '设计说明书.html')
    md2html.convert(md_path, html_path)
    html = open(html_path, encoding='utf-8').read()
    html = html.replace('</head>', css + '</head>')

    html = html.replace('<table>\n<tr><th>计算及说明</th>',
                        '<table class="t19">\n<colgroup><col style="width:52%">'
                        '<col style="width:30%"><col style="width:18%"></colgroup>\n'
                        '<tr><th>计算及说明</th>', 1)
    print('三栏表:', html.count('class="t19"'))

    n = 0
    for k, (src, cap) in WRAP.items():
        svg = open(os.path.join(W, src), encoding='utf-8').read()
        svg = re.sub(r'^\s*<\?xml[^>]*\?>', '', svg).strip()
        svg = svg.replace('<svg ', '<svg preserveAspectRatio="xMidYMid meet" style="width:100%;height:auto" ', 1)
        block = '<div class="figwrap">' + svg + '<div class="figcap">' + cap + '</div></div>'
        for pat in ('<p>' + k + '</p>', k):
            if pat in html:
                html = html.replace(pat, block); n += 1; break
        else:
            print('!! 未找到占位符', k)

    for k, src in BARE.items():
        svg = open(os.path.join(W, src), encoding='utf-8').read()
        svg = re.sub(r'^\s*<\?xml[^>]*\?>', '', svg).strip()
        svg = svg.replace('<svg ', '<svg preserveAspectRatio="xMidYMid meet" style="width:100%;height:auto" ', 1)
        if k in html:
            html = html.replace(k, svg); n += 1
        else:
            print('!! 未找到占位符', k)

    open(html_path, 'w', encoding='utf-8').write(html)
    print('插图替换：', n, '/', len(WRAP) + len(BARE))
    pdf = md2html.print_pdf(html_path, os.path.join(W, '设计说明书.pdf'))
    print('PDF:', pdf, os.path.getsize(pdf), 'bytes')
