"""Does the compiled program ever fuse a product and a sum into one rounding? Hypothesis A1 of EXACTNESS.md, on this computer.

    python object_code.py --out <folder>

Every kernel is compiled again, because a stored one keeps no assembly, and its functions are searched for fused instructions.
They are allowed in one place, the single-precision filter of the scan, whose rejections have a margin.
"""
import argparse
import pathlib
import re

from common import environment, source_hashes, synthetic, write_json
import numba

from baselines import rules, run as other, structures
from exact_parent import arithmetic, find_parents, scan, tree

ALLOWED = "filter_block"
FUSED = re.compile(r"\bvfn?m(?:add|sub|addsub|subadd)\w*")
LABEL = re.compile(r"^\t\.type\t(\S+),@function", re.MULTILINE)


def kernels():
    """Every compiled function of the package with the argument types of its last calls."""
    c = synthetic.etas(3000, 1)
    for method in ("index", "scan", "definition"):
        find_parents(*c, method=method)
        find_parents(*c, method=method, threads=2, chunk=1000)
    for method in ("strips", "forest", "bands", "spacetime"):
        other.find_parents(method, *c)
    for rule in ("horizon", "coincident at 10 m"):
        rules.apply(rule, *c)
    for module in (arithmetic, tree, scan, structures, rules):
        for name, value in vars(module).items():
            if isinstance(value, numba.core.registry.CPUDispatcher) and value.py_func.__module__ == module.__name__ and value.signatures:
                yield f"{module.__name__}.{name}", value


def fused(kernel):
    """{function: fused instructions} in the assembly of one kernel and of what it calls."""
    again = numba.njit(nogil=True, fastmath=bool(kernel.targetoptions.get("fastmath")))(kernel.py_func)
    counts = {}
    for signature in kernel.signatures:
        again.compile(signature)
    for signature in again.signatures:
        text = again.inspect_asm(signature)
        starts = [(m.start(), m.group(1)) for m in LABEL.finditer(text)]
        for (begin, name), end in zip(starts, [s for s, _ in starts[1:]] + [len(text)]):
            counts[name[:60]] = counts.get(name[:60], 0) + len(FUSED.findall(text[begin:end]))
    return counts


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=pathlib.Path, required=True)
    o = parser.parse_args()
    body = {"processor_seen_by_the_compiler": numba.core.codegen.ll.get_host_cpu_name(), "kernels": {}, "environment": environment(), "sources": source_hashes()}
    for name, kernel in kernels():
        counts = fused(kernel)
        body["kernels"][name] = {"functions": len(counts), "in_the_filter": sum(v for k, v in counts.items() if ALLOWED in k),
                                 "elsewhere": sum(v for k, v in counts.items() if ALLOWED not in k)}
        print(name, body["kernels"][name], flush=True)
    body["none_elsewhere"] = all(k["elsewhere"] == 0 for k in body["kernels"].values())
    write_json(o.out / "object-code.json", body)
    print("no fused operation outside the filter:", body["none_elsewhere"])


if __name__ == "__main__":
    main()
