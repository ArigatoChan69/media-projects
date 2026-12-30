set -eu
bash src/build.sh 1920
POSTER=1 work/render1920 823 1 1
mv work/p823.png output/Thumbnail.png
