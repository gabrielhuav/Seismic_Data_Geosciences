"""Check the comparisons in Table 6 and derive G per later event from unrounded scores."""
import json
import math
import statistics


CATALOGUES = {"scsn-hs2011", "scsn-gc2025", "scedc-qtm", "comcat-global", "geonet-nz"}
LIMITS = ("100 km", "100 lengths", "300 days", "1000 days")
PER_EVENT = {"100 km, matched", "300 days, matched", "300 days, matched without",
             "300 days, whole", "1000 days, matched"}
REFERENCE = "complete; without a limit"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_gain(row, reference, blocks, case):
    """Recompute G from both log-likelihoods and check the 20 blocks where available."""
    gain = row["later_log_likelihood"] - reference["later_log_likelihood"]
    spread, fit = row["gain_error"], row["fit"]
    if not fit["converged"] or fit["at_the_edge_of_the_box"]:
        raise ValueError(f"Unreliable fit in Table 6: {case}")
    if not (math.isfinite(gain) and math.isclose(gain, row["gain"], abs_tol=1e-7)
            and math.isfinite(spread) and spread >= 0):
        raise ValueError(f"Invalid gain or dispersion in Table 6: {case}")
    if blocks is not None:
        gains = blocks["gain_by_block"]
        if not (len(gains) == 20 and math.isclose(math.fsum(gains), gain, abs_tol=1e-7)
                and math.isclose(statistics.stdev(gains) * math.sqrt(20), spread, abs_tol=1e-7)):
            raise ValueError(f"Inconsistent block scores in Table 6: {case}")
    return gain


def collect(values, folder):
    """Add later.<catalogue>.<fit>[ without].per_event alongside model_values' G and dispersion."""
    blocks = read(folder / "added" / "later_blocks.json")["catalogues"]
    regional = read(folder / "added" / "region.json")["catalogues"]
    if set(blocks) != CATALOGUES or set(regional) != CATALOGUES - {"comcat-global"}:
        raise ValueError("Unexpected catalogue set for Table 6")
    for name, data in blocks.items():
        later = read(folder / "later" / f"{name}-{data['smallest_magnitude']}.json")
        n, scores = later["later_events"], later["scores"]
        if (later["catalogue"] != name or not isinstance(n, int) or n <= 0
                or any(later[k] != data[k] for k in ("smallest_magnitude", "background", "later_events"))):
            raise ValueError(f"Inconsistent later period in Table 6: {name}")
        for limit in LIMITS:
            matched = scores[f"{limit}, matched; with its limit"]["fit"]
            if scores[f"{limit}, matched; without a limit"]["fit"] != matched:
                raise ValueError(f"Changed fit when removing the scoring limit: {name}, {limit}")
            if limit != "100 km" and scores[f"{limit}, whole; without a limit"]["fit"]["pairs"] != matched["pairs"]:
                raise ValueError(f"Different pair counts between fitting compensators: {name}, {limit}")

        for label, row in scores.items():
            fit, rule = label.split("; ")
            extended = fit.endswith(", matched") and rule == "without a limit"
            # For the extra untruncated evaluations only the aggregate dispersion was retained.
            saved = None if extended else data["laws"][label]
            gain = check_gain(row, scores[REFERENCE], saved, (name, label))
            key = fit + (" without" if extended else "")
            if key in PER_EVENT:
                values[f"later.{name}.{key}.per_event"] = f"{gain / n:+.4f}".replace("-", "−")

        limit = "300 days, matched; with its limit"
        bounded = scores[limit]["gain"]
        extended_gain = scores["300 days, matched; without a limit"]["gain"]
        whole = scores["300 days, whole; without a limit"]["gain"]
        values[f"later.{name}.extension"] = f"{extended_gain - bounded:+.1f}".replace("-", "−")
        values[f"later.{name}.refit"] = f"{whole - extended_gain:+.1f}".replace("-", "−")
        if name == "scedc-qtm":
            study = read(folder / "added" / "first_of_repeats.json")["catalogues"][name]
            original = study["background_of_the_study"]
            first = study["backgrounds"][original]["later"]["laws"]["300 days, matched"]
            if not (first["gain"] < 0 and bounded < 0 and original == data["background"] == study["background_chosen"]):
                raise ValueError("Unexpected first-occurrence comparison")
            values[f"first.{name}.loss_reduction"] = f"{100 * (1 - first['gain'] / bounded):.1f}"

        if name in regional:
            box = regional[name]
            if (box["later"]["later_events"] != n
                    or any(box[k] != later[k] for k in ("smallest_magnitude", "background"))):
                raise ValueError(f"Non-comparable regional fit in Table 6: {name}")
            for limit in ("100 km", "300 days"):
                row = box["later"]["ends"][limit]
                if not (row["sound"] and math.isfinite(row["later_gain"])
                        and math.isfinite(row["later_error"]) and row["later_error"] > 0):
                    raise ValueError(f"Invalid regional comparison in Table 6: {name}, {limit}")
