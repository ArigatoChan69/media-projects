set -eu
cd "$(dirname "$0")/../.."
zip -q -r cpu-comparison/output/Editable_Project.zip cpu-comparison/{README.md,SOURCES.md,requirements.txt,src,components,scenes,assets,blender,data,scripts,audio/*.py,audio/vo*.wav,previews/draft.mp4,output/Intel_vs_AMD_Captions.srt,output/Intel_vs_AMD_Narration.txt} -x '*/__pycache__/*'
unzip -tq cpu-comparison/output/Editable_Project.zip
