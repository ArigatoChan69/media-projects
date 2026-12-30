set -eu
for n in "$@";do work/master $((n*60)) 1 1;done
python3 src/preview.py "$@"
