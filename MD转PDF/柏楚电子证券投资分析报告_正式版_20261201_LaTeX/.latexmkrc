my $sep = ($^O eq 'MSWin32') ? ';' : ':';
$ENV{'TEXINPUTS'}='./texmf/tex//'.$sep.($ENV{'TEXINPUTS'} // '');
my $bin = $ENV{'TEXLIVE_BIN'} // 'D:/texlive/2023/bin/windows';
$xelatex='"'.$bin.'/xelatex.exe" -no-pdf -interaction=nonstopmode -file-line-error -halt-on-error %O %S';
$xdvipdfmx='"'.$bin.'/xdvipdfmx.exe" -o %D %O %S';
$pdf_mode=5;
