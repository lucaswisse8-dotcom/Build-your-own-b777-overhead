python3 build.py && "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --disable-gpu --user-data-dir=$PWD/chr --allow-file-access-from-files --no-pdf-header-footer --print-to-pdf=$PWD/h.pdf file://$PWD/h.html 2>/dev/null
rm -f pg-*.png; pdftoppm -r 60 -png h.pdf pg; ls -la h.pdf; ls pg-*|wc -l
