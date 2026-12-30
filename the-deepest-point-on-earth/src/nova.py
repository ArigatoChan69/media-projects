import numpy as np, os, re, sys, wave, json, ctypes as C

sys.path.insert(0, "work/tts")
import espeakng_loader as es, onnx, onnxruntime as ort

base = "work/tts/"
lib = C.CDLL(es.get_library_path())
lib.espeak_Initialize(2, 0, os.fsencode(es.get_data_path()), 0)
lib.espeak_SetVoiceByName(b"en-us")
lib.espeak_TextToPhonemes.restype = C.c_char_p


def ipa(text):
    p = C.c_char_p(text.encode())
    out = []
    while p.value:
        out.append(lib.espeak_TextToPhonemes(C.byref(p), 1, 2).decode())
    s = " ".join(out)
    for x, y in [
        ("aɪ", "I"),
        ("aʊ", "W"),
        ("ɔɪ", "Y"),
        ("oʊ", "O"),
        ("eɪ", "A"),
        ("tʃ", "ʧ"),
        ("dʒ", "ʤ"),
        ("ɚ", "əɹ"),
        ("ɝ", "ɜːɹ"),
        ("ɾ", "ɾ"),
        ("ɬ", "l"),
        ("ɐ", "ə"),
        ("ɹ̩", "əɹ"),
        ("n̩", "ən"),
        ("l̩", "əl"),
        ("ːː", "ː"),
    ]:
        s = s.replace(x, y)
    return s.replace("hˈædəl", "hˈAdəl")


vocab = json.load(open(base + "tokenizer.json"))["model"]["vocab"]
m = onnx.load(base + "model_quantized.onnx")
m.graph.output.append(
    onnx.helper.make_tensor_value_info(
        "/encoder/Clip_output_0", onnx.TensorProto.FLOAT, None
    )
)
opt = ort.SessionOptions()
opt.intra_op_num_threads = 3
session = ort.InferenceSession(m.SerializeToString(), opt)
del m
voice = sum(
    np.fromfile(base + "af_" + x + ".bin", np.float32).reshape(-1, 256) * w
    for x, w in [("heart", 0.59), ("bella", 0.24), ("sky", 0.17)]
)


def speak(line, speed=1.0):
    line = line.replace("...", "…")
    parts = []
    words = line.split()
    for part in re.split("([,.?!…])", line):
        if part.strip():
            parts.append(ipa(part.strip()) if part not in ",.?!…" else part)
    ph = re.sub(r" ([,.?!…])", r"\1", " ".join(parts)).replace("  ", " ")
    chars = "".join(c for c in ph if c in vocab)
    ids = np.array([[0] + [vocab[c] for c in chars] + [0]], np.int64)
    wav, d = session.run(
        None,
        {
            "input_ids": ids,
            "style": voice[[len(chars) - 1]],
            "speed": np.array([speed], np.float32),
        },
    )
    y = wav.flatten()
    d = d.flatten()
    ts = np.r_[0, d.cumsum()] * len(y) / d.sum()
    edges = [ts[m.start() + 1] for m in re.finditer(r"\S+", chars)] + [ts[-2]]
    if len(edges) != len(words) + 1:
        print("split", words, chars, flush=True)
        edges = np.interp(
            np.r_[0, np.cumsum([len(w) + 1 for w in words])],
            [0, len(line) + 1],
            [ts[1], ts[-2]],
        )
    return y, np.array(edges), chars


def write(path, y):
    with wave.open(path, "wb") as w:
        w.setparams((1, 2, 24000, len(y), "NONE", "none"))
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    s = (
        open("production-brief.txt")
        .read()
        .split("00:00–00:25 — THE INVITATION")[1]
        .split("14. PREMIUM")[0]
    )
    lines = [
        " ".join(p.split())
        for p in re.split(r"\n\s*\n", s)
        if p.strip() and not p.strip().startswith(("[", "-", "="))
    ]
    lines[77] = "We're approaching ten thousand meters."
    for i, line in enumerate(lines):
        print(i, line, flush=True)
    for i, line in enumerate(lines):
        file = base + str(i) + ".npz"
        if os.path.exists(file):
            continue
        y, e, ph = speak(line, 0.97 if i < 6 else 1.02)
        print(i, round(len(y) / 24000, 2), ph, flush=True)
        np.savez(file, y=y, e=e, line=line)
        if i == 4:
            write(
                "work/hello.wav",
                np.concatenate(
                    [np.load(base + str(j) + ".npz")["y"] for j in range(5)]
                ),
            )
