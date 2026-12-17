"""Minimal Supertonic-2 ONNX runner (Korean TTS)."""
import json, os, re
from unicodedata import normalize
import numpy as np
import onnxruntime as ort


class Supertonic:
    def __init__(self, model_dir):
        onnx = os.path.join(model_dir, "onnx")
        cfg = json.load(open(os.path.join(onnx, "tts.json")))
        self.sr = cfg["ae"]["sample_rate"]
        self.base_chunk = cfg["ae"]["base_chunk_size"]
        self.ccf = cfg["ttl"]["chunk_compress_factor"]
        self.ldim = cfg["ttl"]["latent_dim"]
        self.indexer = json.load(open(os.path.join(onnx, "unicode_indexer.json")))
        so = ort.SessionOptions()
        load = lambda n: ort.InferenceSession(os.path.join(onnx, n), so, providers=["CPUExecutionProvider"])
        self.dp = load("duration_predictor.onnx")
        self.enc = load("text_encoder.onnx")
        self.est = load("vector_estimator.onnx")
        self.voc = load("vocoder.onnx")
        self.model_dir = model_dir

    def style(self, name):
        s = json.load(open(os.path.join(self.model_dir, "voice_styles", f"{name}.json")))
        ttl = np.array(s["style_ttl"]["data"], np.float32).reshape(s["style_ttl"]["dims"])
        dp = np.array(s["style_dp"]["data"], np.float32).reshape(s["style_dp"]["dims"])
        return ttl, dp

    def _ids(self, text, lang):
        text = normalize("NFKD", text)
        text = re.sub(r"\s+", " ", text).strip()
        if not re.search(r"[.!?,]$", text):
            text += "."
        text = f"<{lang}>{text}</{lang}>"
        ids = np.array([[self.indexer[ord(c)] for c in text]], np.int64)
        mask = np.ones((1, 1, ids.shape[1]), np.float32)
        return ids, mask

    def synth(self, text, style, lang="ko", steps=10, speed=1.0, seed=0):
        ttl, dpst = style
        ids, mask = self._ids(text, lang)
        dur, *_ = self.dp.run(None, {"text_ids": ids, "style_dp": dpst, "text_mask": mask})
        dur = dur / speed
        emb, *_ = self.enc.run(None, {"text_ids": ids, "style_ttl": ttl, "text_mask": mask})
        wav_len = int(dur[0] * self.sr)
        chunk = self.base_chunk * self.ccf
        lat_len = (wav_len + chunk - 1) // chunk
        rng = np.random.default_rng(seed)
        xt = rng.standard_normal((1, self.ldim * self.ccf, lat_len)).astype(np.float32)
        lmask = np.ones((1, 1, lat_len), np.float32)
        tot = np.array([steps], np.float32)
        for k in range(steps):
            xt, *_ = self.est.run(None, {"noisy_latent": xt, "text_emb": emb, "style_ttl": ttl,
                                        "text_mask": mask, "latent_mask": lmask,
                                        "current_step": np.array([k], np.float32), "total_step": tot})
        wav, *_ = self.voc.run(None, {"latent": xt})
        return wav[0, :wav_len]
