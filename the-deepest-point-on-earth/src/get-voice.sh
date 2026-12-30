set -e
base=https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main
for x in onnx/model_quantized.onnx voices/af_heart.bin voices/af_bella.bin voices/af_sky.bin tokenizer.json config.json; do test -s ${x##*/} || curl -fLsS --retry 2 "$base/$x" -o ${x##*/}; done
python3 -m pip install --no-cache-dir --target . espeakng-loader==0.2.4 ml_dtypes==0.7.0 onnx==1.24.0 --no-deps -q
