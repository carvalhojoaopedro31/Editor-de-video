import importlib.util, json, os, subprocess, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__)); SC = os.path.dirname(HERE)
spec = importlib.util.spec_from_file_location("find_clips", os.path.join(SC, "find-clips.py"))
fc = importlib.util.module_from_spec(spec); spec.loader.exec_module(fc)


def talk(sentences, gap=0.3, wps=3.0):
    """frases -> palavras com tempo (wps palavras por segundo)"""
    out, t = [], 0.0
    for s in sentences:
        for w in s.split():
            out.append({"text": w, "start": t, "end": t + 0.8 / wps}); t += 1 / wps
        t += gap
    return out


class FindClips(unittest.TestCase):
    def test_prefers_hook_and_avoids_overlap(self):
        filler = "e aí a gente foi lá e ficou um tempo parado esperando sem nada acontecer mesmo."
        hook = "Você sabia que 90 por cento das pessoas erram isso no seguro do carro?"
        body = "O erro é não ler a franquia antes de assinar o contrato com a seguradora agora."
        sents = [filler] * 6 + [hook] + [body] * 3 + [filler] * 6
        clips = fc.best(fc.candidates(fc.sentences(talk(sents)), 15, 30), top=3)
        self.assertTrue(clips[0]["hook"].startswith("Você sabia") or any(c["hook"].startswith("Você sabia") for c in clips))
        for a, b in zip(clips, clips[1:]):
            self.assertLessEqual(a["end"], b["start"])
        self.assertTrue(all(15 <= c["dur"] <= 30 for c in clips))

    def test_weak_start_scores_lower(self):
        s1 = fc.sentences(talk(["Como pagar menos no seguro do carro em 2027?"]))
        s2 = fc.sentences(talk(["e então pagar menos no seguro do carro em 2027."]))
        self.assertGreater(fc.score(s1), fc.score(s2))


class Reframe(unittest.TestCase):
    def check(self, mode, x="0.5"):
        with tempfile.TemporaryDirectory() as d:
            src, out = os.path.join(d, "src.mp4"), os.path.join(d, "out.mp4")
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=1920x1080:r=60:d=6", "-f", "lavfi",
                            "-i", "sine=d=6", "-c:v", "libx264", "-c:a", "aac", "-shortest", src], check=True)
            subprocess.run(["python3", os.path.join(SC, "reframe-vertical.py"), "--in", src, "--start", "1", "--end", "4",
                            "--out", out, "--mode", mode, "--x", x], check=True, capture_output=True)
            p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", out],
                                          capture_output=True, text=True).stdout)
            v = [s for s in p["streams"] if s["codec_type"] == "video"][0]
            self.assertEqual((v["width"], v["height"], v["avg_frame_rate"], v.get("color_primaries")), (1080, 1920, "30/1", "bt709"))
            self.assertAlmostEqual(float(p["format"]["duration"]), 3.0, delta=0.1)

    def test_crop_fixed(self): self.check("crop")
    def test_crop_keyframed(self): self.check("crop", "0:0.3,2:0.7")
    def test_fit_blur(self): self.check("fit")


if __name__ == "__main__":
    unittest.main()
