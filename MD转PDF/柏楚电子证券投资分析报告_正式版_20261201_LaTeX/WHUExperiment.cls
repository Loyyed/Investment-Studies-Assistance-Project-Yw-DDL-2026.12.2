\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{WHUExperiment}[2026/12/01 Securities report adaptation]
\LoadClass[UTF8,fontset=fandol,zihao=-4,a4paper,oneside,openany]{ctexbook}
\RequirePackage[top=2.3cm,bottom=2.1cm,left=2.4cm,right=2.4cm,includefoot]{geometry}
\RequirePackage{graphicx,booktabs,longtable,array,tabularx,float,amsmath,amssymb,caption,needspace,fancyhdr,hyperref,bookmark}
\hypersetup{unicode=true,colorlinks=true,allcolors=black,hypertexnames=false}
\pagestyle{fancy}\fancyhf{}\renewcommand{\headrulewidth}{0pt}\fancyfoot[C]{\thepage}
\fancypagestyle{plain}{\fancyhf{}\renewcommand{\headrulewidth}{0pt}\fancyfoot[C]{\thepage}}
\ctexset{chapter={name={第,章},number=\arabic{chapter},format=\Large\heiti,beforeskip=8pt,afterskip=20pt},section={format=\large\heiti,beforeskip=15pt,afterskip=8pt},subsection={format=\normalsize\heiti}}
\captionsetup{font=small,labelfont=bf,labelsep=quad}
\endinput
