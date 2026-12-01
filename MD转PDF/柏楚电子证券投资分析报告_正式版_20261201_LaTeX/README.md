# 柏楚电子正式证券投资分析报告

制作人刘翔宇*（2026281050054）。参与人熊梓晗（2026281050053）、李辉阳（2026281050052）、邓家堃（2026281050207）、伊克兰·穆提拉（2026281050061）。成稿日2026-12-01，研究底稿11.30日晚新版，市场比较窗口2026-11-12上海收盘。

在本目录运行：

```text
python -X utf8 build.py
python -X utf8 verify.py
```

build.py从同级审校目录的研究源稿与data/统一生成同文Markdown、pages/、18幅矢量图，再调用latexmk+XeLaTeX。成品复制到上一级固定文件名。main.tex依次载入新封面、摘要、目录、11章及参考资料。

本机：Python3.12.4，matplotlib3.8.4、mistune2.0.4、beautifulsoup4 4.12.3、PyMuPDF；TeX Live2023、latexmk4.79。正文Fandol宋体、黑体标题，封面姓名采用SimSun以覆盖“堃”字，英数TeX Gyre Termes，图形SimSun（系统已安装，不分发字体文件）。所有字体嵌入。

Windows默认工具目录D:/texlive/2023/bin/windows；可设置TEXLIVE_BIN覆盖，FORMAL_BUILD_DIR指定临时编译目录。配置保留texmf搜索路径及系统路径，明确调用同一发行版，避免MiKTeX混入。全页PNG和冗长日志留本机忽略缓存。PDF与文本生成不需要原始年报或私人会话载荷。

参考指定申万大师工程实际排版模式，独立重写适用类与封面；未复制其他课题正文、作者、徽标、历史PDF或私有数据。详细模板说明、源稿映射、数字核对和逐页验收见同级审校目录。
