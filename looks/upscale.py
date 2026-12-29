"""Makes a small AI clip sharp enough for a phone screen. python looks/upscale.py <in video> <out.mp4>
Real-ESRGAN's small general model (BSD licence), blended with its softer sister so that it cleans without plastic edges.
The network is rebuilt for onnxruntime from the published weights, so that no PyTorch is needed."""
import collections, os, pickle, subprocess, sys, urllib.request, zipfile
import cv2, numpy as np, onnxruntime as ort
from onnx import helper as h, numpy_helper as nh, TensorProto as T
def weights(n):   # reads a PyTorch file without PyTorch
    p = f"/tmp/{n}.pth"
    if not os.path.exists(p): urllib.request.urlretrieve(f"https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/{n}.pth", p)
    z = zipfile.ZipFile(p); root = z.namelist()[0].split("/")[0]
    class U(pickle.Unpickler):   # only the two things a weights file needs
        def find_class(s, m, c):
            if c == "_rebuild_tensor_v2": return lambda st, off, size, *_: st[off:off + int(np.prod(size))].reshape(size)
            if c == "OrderedDict": return collections.OrderedDict
            if c.endswith("Storage"): return {"FloatStorage": np.float32, "HalfStorage": np.float16}[c]
            raise pickle.UnpicklingError(c)
        def persistent_load(s, q): return np.frombuffer(z.read(f"{root}/data/{q[2]}"), q[1])
    return U(z.open(f"{root}/data.pkl")).load()["params"]
def build(k=.5):
    a, b = weights("realesr-general-x4v3"), weights("realesr-general-wdn-x4v3"); w = {n: (a[n] * k + b[n] * (1 - k)).astype(np.float32) for n in a}; nodes = []; init = []; x = "x"
    for i in sorted({int(n.split(".")[1]) for n in w}):
        for s in ("weight", "bias"):
            if (n := f"body.{i}.{s}") in w: init.append(nh.from_array(w[n].reshape(-1, 1, 1) if w[n].ndim == 1 and s == "weight" else w[n], n))
        nodes.append(h.make_node("Conv", [x, f"body.{i}.weight", f"body.{i}.bias"], [f"o{i}"], pads=[1] * 4) if f"body.{i}.bias" in w else h.make_node("PRelu", [x, f"body.{i}.weight"], [f"o{i}"])); x = f"o{i}"
    init.append(nh.from_array(np.array([1, 1, 4, 4], np.float32), "sc")); nodes += [h.make_node("DepthToSpace", [x], ["d"], blocksize=4, mode="CRD"), h.make_node("Resize", ["x", "", "sc"], ["n"], mode="nearest", coordinate_transformation_mode="asymmetric", nearest_mode="floor"), h.make_node("Add", ["d", "n"], ["y"])]
    g = h.make_graph(nodes, "up", [h.make_tensor_value_info("x", T.FLOAT, [1, 3, None, None])], [h.make_tensor_value_info("y", T.FLOAT, None)], init)
    return ort.InferenceSession(h.make_model(g, opset_imports=[h.make_opsetid("", 17)], ir_version=8).SerializeToString(), sess_options=slim(), providers=["CPUExecutionProvider"])
def slim():      # as many threads as the caller wants (UP_THREADS), so that four processes do not stand in each other's way
    o = ort.SessionOptions(); o.intra_op_num_threads = int(os.environ.get("UP_THREADS", 0)); return o
net = build()
def up(f, w=1080):   # a picture in BGR, any size, comes back w wide
    y = net.run(None, {"x": f[..., ::-1].transpose(2, 0, 1)[None].astype(np.float32) / 255})[0][0].clip(0, 1).transpose(1, 2, 0)[..., ::-1]
    return cv2.resize((y * 255).astype(np.uint8), (w, round(f.shape[0] * w / f.shape[1] / 2) * 2), interpolation=cv2.INTER_AREA)
if __name__ == "__main__":
    c = cv2.VideoCapture(sys.argv[1]); p = None
    while True:
        ok, f = c.read()
        if not ok: break
        g = up(f)
        if p is None: p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{g.shape[1]}x{g.shape[0]}", "-r", "24", "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
        p.stdin.write(g.tobytes())
    p.stdin.close(); p.wait()
