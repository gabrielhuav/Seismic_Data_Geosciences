"""Added after the freeze: make the timed version of the public program of Kasahara (2016) from its source, which is not distributed here (GPL-3.0).

    python added/prepare_original.py --source zaliapin_ben_zion_2013.cpp --out FOLDER

The source is that of github.com/kshramt/trial_kshramt, folder ZaliapinBen-Zion2013, commit a885880. The script checks its hash, changes the lines named
below and writes a header that stands in for GeographicLib with the great circle of this package. Nothing of the search itself is changed. The result is a
modified version of a GPL-3.0 program and keeps its licence. Compile it in FOLDER with

    g++ -O3 -march=native -std=c++14 -include algorithm -include cmath -include numeric -I. search_only.cpp -o search_only.exe

and give the program to added/original_program.py. For added/original_unchanged.py the source is compiled as it is, with the option -ffp-contract=off and the
files of src/ of GeographicLib 2.8 (these with -std=c++17); without that option the compiler fuses products, and two events at the same epicentre stand
1e-10 m apart.
"""
import argparse
import hashlib
import pathlib

SOURCE = "9fb68bd36cb84fb6ada4fecc1b456942e98de178eb0a82607ff2c19281c11e34"
ADDED = {                                                                       # after these lines, counted from 1
    9: ["#include <chrono>", "#include <algorithm>", "#include <cmath>"],
    210: ["  const auto clock_start = chrono::steady_clock::now();"],           # the catalogue is in memory
    224: ["  vector<int> found(n, -1);", "  vector<double> value(n);"],
    275: ["    found[j] = i_best; value[j] = log_etaij_best;"],
    277: ['  cerr << "search_s " << chrono::duration<double>(chrono::steady_clock::now() - clock_start).count() << "\\n";',
          '  for (int j = n - 1; j > 0; j--) cout << j << "\\t" << found[j] << "\\t" << value[j] << "\\n";'],
}
REMOVED = range(259, 276)                                                       # the program writes sixteen columns per event here, inside the search
HEADER = """// Ours: stands in for GeographicLib, with the distance of our package (great circle, sphere of 6367.3 km), in metres.
#pragma once
#include <cmath>
#include <algorithm>
namespace GeographicLib { struct Geodesic {
  static Geodesic WGS84() { return {}; }
  void Inverse(double a, double b, double c, double d, double& s) const {
    const double k = 3.14159265358979323846 / 180, u = std::sin((c - a) * k / 2), v = std::sin((d - b) * k / 2);
    s = 2 * 6367300.0 * std::asin(std::min(1.0, std::sqrt(u * u + std::cos(a * k) * std::cos(c * k) * v * v))); } }; }
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=pathlib.Path, required=True)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    text = options.source.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(text).hexdigest() != SOURCE:
        raise SystemExit("this is not the source of commit a885880")
    lines = []
    for number, line in enumerate(text.decode("utf-8").splitlines(), 1):
        if number not in REMOVED:
            lines.append(line)
        lines += ADDED.get(number, [])
    (options.out / "GeographicLib").mkdir(parents=True, exist_ok=True)
    (options.out / "GeographicLib" / "Geodesic.hpp").write_text(HEADER, encoding="utf-8", newline="\n")
    (options.out / "search_only.cpp").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(options.out / "search_only.cpp")


if __name__ == "__main__":
    main()
