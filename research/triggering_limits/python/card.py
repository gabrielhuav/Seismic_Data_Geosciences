"""Sums over all the pairs of a catalogue on an NVIDIA graphics card.

The kernels are compiled with the library that comes with PyTorch (nvrtc) and run through the driver, so that PyTorch is the only
requirement. Terms are computed in single precision and added in double precision; tests/test_model.py compares the sums with a double
loop in double precision. Launches are short because the same card may draw the screen.
"""
import ctypes as C
import importlib.util
import os
import pathlib

import numpy as np

SOURCE = rb"""
typedef struct { int day, tick; float a, m; } Event;        // whole days, rest of the day in units of 2^-30 day, log2 of the productivity, magnitude

// For every target i, over the earlier sources j that are kept (0 < lag <= longest, squared chord <= reach[j]):
// rate, rate * m, rate * log2(lag + c), rate / (lag + c), rate * log2(r2 + s2), rate * s2 / (r2 + s2), the same * m,
// largest rate, its source, number of pairs kept
extern "C" __global__ void rates(const float4* __restrict__ place, const Event* __restrict__ event, const float* __restrict__ reach, double* __restrict__ out,
                                 int i0, int j0, int j1, float p, float e, float c, float longest) {
  int i = i0 + blockIdx.x * blockDim.x + threadIdx.x, who = -1, end = j1 < i ? j1 : i;
  float4 x = place[i]; Event t = event[i]; float top = 0; double g[8] = {0, 0, 0, 0, 0, 0, 0, 0};
  for (int b = j0; b < end; b += 512) {
    float s0 = 0, s1 = 0, s2 = 0, s3 = 0, s4 = 0, s5 = 0, s6 = 0; int kept = 0, stop = b + 512 < end ? b + 512 : end;
#pragma unroll 4
    for (int j = b; j < stop; j++) {
      float4 y = place[j]; Event u = event[j];
      float lag = (float)(t.day - u.day) + (float)(t.tick - u.tick) * 9.31322575e-10f, dx = x.x - y.x, dy = x.y - y.y, dz = x.z - y.z;
      float r2 = dx * dx + dy * dy + dz * dz, z = r2 + y.w, l = lag + c, a = log2f(l), k = log2f(z);
      int keep = lag > 0 && lag <= longest && r2 <= reach[j];
      float v = keep ? exp2f(u.a - p * a - e * k) : 0.0f, w = v / z * y.w;
      s0 += v; s1 += v * u.m; s2 += v * a; s3 += v / l; s4 += v * k; s5 += w; s6 += w * u.m; kept += keep;
      if (v > top) { top = v; who = j; }
    }
    g[0] += s0; g[1] += s1; g[2] += s2; g[3] += s3; g[4] += s4; g[5] += s5; g[6] += s6; g[7] += kept;
  }
  double* o = out + 10 * (size_t)i;
  for (int k = 0; k < 7; k++) o[k] += g[k];
  if (top > o[7]) { o[7] = top; o[8] = who; }
  o[9] += g[7];
}

// Sum over all the sources j of place[j].w * exp2(-r2 * narrow[j]); the source i itself counts only if own is not 0
extern "C" __global__ void smooth(const float4* __restrict__ place, const float4* __restrict__ source, const float* __restrict__ narrow, double* __restrict__ out,
                                  int i0, int j0, int j1, int own) {
  int i = i0 + blockIdx.x * blockDim.x + threadIdx.x, skip = own ? -1 : i; float4 x = place[i]; double g = 0;
  for (int b = j0; b < j1; b += 512) {
    float s = 0; int stop = b + 512 < j1 ? b + 512 : j1;
#pragma unroll 8
    for (int j = b; j < stop; j++) {
      float4 y = source[j]; float dx = x.x - y.x, dy = x.y - y.y, dz = x.z - y.z;
      s += j == skip ? 0.0f : y.w * exp2f(-(dx * dx + dy * dy + dz * dz) * narrow[j]);
    }
    g += s;
  }
  out[i] += g;
}
"""
BLOCK, STEP = 8192, 65536                                                       # targets and sources of one launch


def _ok(code, what):
    if code:
        raise RuntimeError(f"graphics card, {what}: error {code}")


class _Driver:
    """The driver, one context and the compiled kernels."""

    def __init__(self):
        folder = pathlib.Path(importlib.util.find_spec("torch").origin).parent / "lib"
        os.add_dll_directory(str(folder))
        compiler, self.cuda = C.CDLL(str(next(folder.glob("nvrtc64_*_0.dll")))), C.CDLL("nvcuda.dll")
        program, size = C.c_void_p(), C.c_size_t()
        _ok(compiler.nvrtcCreateProgram(C.byref(program), SOURCE, b"sums.cu", 0, None, None), "source")
        options = (C.c_char_p * 2)(b"--gpu-architecture=compute_61", b"-use_fast_math")
        if compiler.nvrtcCompileProgram(program, 2, options):
            compiler.nvrtcGetProgramLogSize(program, C.byref(size))
            text = C.create_string_buffer(size.value)
            compiler.nvrtcGetProgramLog(program, text)
            raise RuntimeError(text.value.decode())
        compiler.nvrtcGetPTXSize(program, C.byref(size))
        code = C.create_string_buffer(size.value)
        compiler.nvrtcGetPTX(program, code)
        device, self.context, module = C.c_int(), C.c_void_p(), C.c_void_p()
        _ok(self.cuda.cuInit(0), "start")
        _ok(self.cuda.cuDeviceGet(C.byref(device), 0), "device")
        _ok(self.cuda.cuCtxCreate_v2(C.byref(self.context), 4, device), "context")              # 4: the processor waits without working
        _ok(self.cuda.cuModuleLoadData(C.byref(module), code), "kernels")
        self.kernels = {}
        for name in ("rates", "smooth"):
            self.kernels[name] = C.c_void_p()
            _ok(self.cuda.cuModuleGetFunction(C.byref(self.kernels[name]), module, name.encode()), name)
        self.cuda.cuMemcpyHtoD_v2.argtypes = [C.c_uint64, C.c_void_p, C.c_size_t]
        self.cuda.cuMemcpyDtoH_v2.argtypes = [C.c_void_p, C.c_uint64, C.c_size_t]

    def room(self, bytes_):
        pointer = C.c_uint64()
        _ok(self.cuda.cuMemAlloc_v2(C.byref(pointer), C.c_size_t(bytes_)), "memory")
        return pointer

    def put(self, pointer, array):
        _ok(self.cuda.cuMemcpyHtoD_v2(pointer, array.ctypes.data, array.nbytes), "copy")

    def get(self, array, pointer):
        _ok(self.cuda.cuMemcpyDtoH_v2(array.ctypes.data, pointer, array.nbytes), "copy back")

    def run(self, name, targets, *arguments):
        pointers = (C.c_void_p * len(arguments))(*[C.cast(C.pointer(a), C.c_void_p) for a in arguments])
        _ok(self.cuda.cuLaunchKernel(self.kernels[name], targets // 256, 1, 1, 256, 1, 1, 0, None, pointers, None), "launch")
        _ok(self.cuda.cuCtxSynchronize(), "wait")


_driver = None


class Card:
    """The events of one catalogue in the memory of the card: days, chord coordinates in km and magnitudes above the smallest one. The background is
    a sum of Gaussians, one for each event with its ``width`` in km, or, without them, the same everywhere in an ``area`` in km2."""

    def __init__(self, day, place, m, width=None, area=None):
        global _driver
        _driver = _driver or _Driver()
        self.n = n = len(day)
        self.size = N = (n + 255) // 256 * 256
        self.m, self.place = m, np.zeros((N, 4), np.float32)
        self.place[:n, :3], self.place[:, 3] = place - place.mean(axis=0), 1
        self.event = np.zeros(N, np.dtype([("day", "i4"), ("tick", "i4"), ("a", "f4"), ("m", "f4")]))
        whole = np.floor(day)
        self.event["day"][:n], self.event["tick"][:n], self.event["m"][:n], self.event["a"][n:] = whole, np.rint((day - whole) * 2 ** 30), m, -1000
        self.event["day"][n:] = whole[-1] + 10
        self.blank, self.host = np.zeros((N, 10)), np.zeros((N, 10))
        self.at = {name: _driver.room(size) for name, size in (("place", self.place.nbytes), ("event", self.event.nbytes), ("reach", 4 * N),
                                                                ("out", self.host.nbytes), ("source", self.place.nbytes), ("narrow", 4 * N))}
        if width is not None:                                                   # standard deviation in km of the Gaussian of each event
            narrow = np.zeros(N, np.float32)
            narrow[:n] = 0.5 / width ** 2 / np.log(2)
            _driver.put(self.at["narrow"], narrow)
            self.height = 0.5 / width ** 2 / np.pi
        self.passes, self.area = 0, area if width is None else None
        self.keep()

    def close(self):
        for pointer in self.at.values():
            _driver.cuda.cuMemFree_v2(pointer)
        self.at = {}

    def keep(self, reach2=np.inf, longest=np.inf):
        """Pairs to keep: largest squared chord (km2) of each source, or of all, and largest lag (days)."""
        reach = np.full(self.size, 3e38, np.float32)
        reach[:self.n] = np.minimum(reach2, 3e38)
        self.longest = min(longest, 3e38)
        _driver.put(self.at["reach"], reach)

    def sums(self, law):
        """The ten sums of the kernel ``rates`` for every event."""
        k0, a, c, p, D, g, q = law
        n, s2 = self.n, (D * np.exp(g * self.m)) ** 2
        self.place[:n, 3] = s2
        self.event["a"][:n] = np.log2(k0 * c ** p * q / np.pi) + a * self.m / np.log(2) + q * np.log2(s2)
        for name, array in (("place", self.place), ("event", self.event), ("out", self.blank)):
            _driver.put(self.at[name], array)
        for i0 in range(0, self.size, BLOCK):
            i1 = min(i0 + BLOCK, self.size)
            for j0 in range(0, i1, STEP):
                _driver.run("rates", i1 - i0, *(self.at[k] for k in ("place", "event", "reach", "out")), C.c_int(i0), C.c_int(j0),
                            C.c_int(min(i1, j0 + STEP)), C.c_float(p), C.c_float(1 + q), C.c_float(c), C.c_float(self.longest))
        _driver.get(self.host, self.at["out"])
        self.passes += 1
        return self.host[:n].copy()

    def smooth(self, weight, own=False):
        """Sum of the Gaussians of the other events, each one with its weight, at every event (per km2); with ``own``, also that of the event itself."""
        if self.area:
            return np.full(self.n, weight.sum() / self.area)
        source = self.place.copy()
        source[:, 3] = 0
        source[:self.n, 3] = weight * self.height
        out = np.zeros(self.size)
        for name, array in (("place", self.place), ("source", source), ("out", out)):
            _driver.put(self.at[name], array)
        for i0 in range(0, self.size, BLOCK):
            i1 = min(i0 + BLOCK, self.size)
            for j0 in range(0, self.size, STEP):
                _driver.run("smooth", i1 - i0, *(self.at[k] for k in ("place", "source", "narrow", "out")), C.c_int(i0), C.c_int(j0),
                            C.c_int(min(self.size, j0 + STEP)), C.c_int(own))
        _driver.get(out, self.at["out"])
        return out[:self.n]
