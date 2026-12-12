import importlib.util, json, os, subprocess, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__)); SC = os.path.dirname(HERE)


def mod(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), os.path.join(SC, name + ".py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


nb, pf = mod("narration-beats"), mod("pick-footage")


def words(spec):
    """spec: lista de (texto, início, fim)"""
    return [{"text": t, "start": s, "end": e} for t, s, e in spec]


class Beats(unittest.TestCase):
    def test_split_on_period_and_pause(self):
        w = words([("Bem-vindo", 0.0, 0.5), ("a", 0.5, 0.6), ("Leonida.", 0.6, 1.2),
                   ("Hoje", 1.5, 1.8), ("vamos", 1.8, 2.1), ("fugir", 2.1, 2.5), ("agora", 3.4, 3.8)])
        b = nb.beats(w, max_dur=6, pause=0.6)
        self.assertEqual([x["text"] for x in b], ["Bem-vindo a Leonida.", "Hoje vamos fugir", "agora"])

    def test_long_sentence_breaks_at_comma(self):
        spec, t = [], 0.0
        for i in range(20):
            txt = "palavra," if i == 9 else "palavra"
            spec.append((txt, t, t + 0.4)); t += 0.45
        b = nb.beats(words(spec), max_dur=6)
        self.assertEqual(len(b), 2)
        self.assertTrue(b[0]["text"].endswith("palavra,"))
        self.assertTrue(all(x["dur"] <= 6 for x in b))


class Pick(unittest.TestCase):
    def test_picks_most_active_and_no_reuse(self):
        act = [[i * 0.5, 10.0 if 20 <= i < 30 else (5.0 if 60 <= i < 70 else 0.2)] for i in range(100)]
        beats = [{"i": 1, "start": 0.3, "end": 3.0, "dur": 2.7}, {"i": 2, "start": 3.2, "end": 6.0, "dur": 2.8}]
        edl = pf.pick(beats, {"gp.mp4": act}, shot_max=4, gap=0.5, tail=0.6)
        self.assertEqual(edl[0]["out_start"], 0.0)                       # sem buraco no começo
        self.assertAlmostEqual(edl[0]["out_end"], edl[1]["out_start"])   # contínuo
        self.assertTrue(10 <= edl[0]["src_start"] < 15)                 # trecho de maior movimento
        self.assertTrue(30 <= edl[1]["src_start"] < 35)                 # segundo melhor, sem repetir
        self.assertAlmostEqual(edl[-1]["out_end"], 6.6)

    def test_avoid_range_is_respected(self):
        act = [[i * 0.5, 10.0 if i < 20 else 1.0] for i in range(100)]
        edl = pf.pick([{"i": 1, "start": 0, "end": 3, "dur": 3}], {"g": act}, avoid={"g": [(0, 12)]}, gap=0)
        self.assertGreaterEqual(edl[0]["src_start"], 12)


class Base(unittest.TestCase):
    def test_builds_1080p_with_narration(self):
        with tempfile.TemporaryDirectory() as d:
            gp, nar, edl, out = (os.path.join(d, x) for x in ("gp.mp4", "nar.wav", "edl.json", "base.mp4"))
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=1280x720:r=60:d=10", "-f", "lavfi",
                            "-i", "sine=f=300:d=10", "-c:v", "libx264", "-c:a", "aac", "-shortest", gp], check=True)
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=f=800:d=4", nar], check=True)
            json.dump([{"beat": 1, "file": gp, "src_start": 1, "src_end": 3, "out_start": 0, "out_end": 2},
                       {"beat": 2, "file": gp, "src_start": 6, "src_end": 8, "out_start": 2, "out_end": 4}], open(edl, "w"))
            subprocess.run(["python3", os.path.join(SC, "base-from-edl.py"), "--edl", edl, "--narration", nar, "--out", out],
                           check=True, capture_output=True)
            p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", out],
                                          capture_output=True, text=True).stdout)
            v = [s for s in p["streams"] if s["codec_type"] == "video"][0]
            self.assertEqual((v["width"], v["height"], v["avg_frame_rate"], v.get("color_primaries")), (1920, 1080, "30/1", "bt709"))
            self.assertAlmostEqual(float(p["format"]["duration"]), 4.0, delta=0.15)


if __name__ == "__main__":
    unittest.main()
