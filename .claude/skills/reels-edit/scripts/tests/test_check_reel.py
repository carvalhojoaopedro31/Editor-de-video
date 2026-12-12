import importlib.util, os, subprocess, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("check_reel", os.path.join(HERE, "..", "check-reel.py"))
cr = importlib.util.module_from_spec(spec); spec.loader.exec_module(cr)


def make(path, w, h, fps, tag=True):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=yellow:s={w}x{h}:r={fps}:d=1",
           "-f", "lavfi", "-i", "sine=f=440:d=1", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest"]
    if tag:
        cmd += ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
    subprocess.run(cmd + [path], check=True)


class CheckReel(unittest.TestCase):
    def test_good_file_passes(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "ok.mp4"); make(p, 1080, 1920, 30)
            self.assertEqual(cr.problems(cr.probe(p)), [])

    def test_wrong_size_fps_and_tags_fail(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "bad.mp4"); make(p, 1920, 1080, 60, tag=False)
            errs = " ".join(cr.problems(cr.probe(p)))
            for word in ("1920x1080", "60.00 fps", "color_primaries"):
                self.assertIn(word, errs)


if __name__ == "__main__":
    unittest.main()
