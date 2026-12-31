"""Fixed-parameter diagnostics and matched refits for Table 5 and the abstract."""
from hashlib import sha256
import json
import math

import numpy as np


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def collect(folder, sets, put):
    """Use unrounded catalogue results. model_values.put also supplies the ranges."""
    added = folder / "added"
    rows = read(added / "excluded_mass.json")["catalogues"]
    both = read(added / "both_definitions.json")["catalogues"]
    with np.load(added / "excluded_mass_backgrounds.npz", allow_pickle=False) as background:
        if not set(rows) == set(both) == set(background) == set(sets):
            raise ValueError("Different catalogues in the Table 5 comparisons")
        for name, row in rows.items():
            floor = sets[name][1]
            directory = folder / "limits" / f"{name}-{floor}"
            ref = read(directory / "complete.json")
            mu = background[name]
            share = ref["background_share"]
            if (ref["catalogue"] != name or row["smallest_magnitude"] != floor
                    or any(ref[k] != row[k] for k in ("smallest_magnitude", "events", "background"))
                    or any(ref[k] != both[name][k] for k in ("smallest_magnitude", "events", "background_share"))
                    or row["E1_arrays_sha256"] != ref["arrays_sha256"]
                    or mu.shape != (ref["events"],) or sha256(mu.tobytes()).hexdigest() != row["background_sha256"]
                    or not math.isclose(share, row["complete_background_share"], abs_tol=1e-5)
                    or not ref["converged"] or ref["at_the_edge_of_the_box"]):
                raise ValueError(f"Inconsistent complete fit for Table 5: {name}")
            for label in ("100 km", "300 days"):
                mass = row["limits"][label]
                mean = mass["mean_percent"]
                change = mass["renormalized_background_change_percent"]
                # Only a fraction of the excluded probability accrues to the background.
                if not 0 <= change * row["complete_background_share"] <= mean + 1e-9 <= 100 + 1e-9:
                    raise ValueError(f"Invalid excluded mass for {name}, {label}")
                put(name, f"mass.{name}.{label}.mean", mean, f"{mean:.2f}")
                put(name, f"mass.{name}.{label}.renormalized", change, f"{change:+.2f}")

                limit = label + ", matched"
                fit = read(directory / f"{limit}.json")
                final = fit["background_share"]
                points = 100 * (final - share)
                if (fit["limit"] != limit or not fit["converged"] or fit["at_the_edge_of_the_box"]
                        or fit["change_percent"] != both[name]["limits"][limit]["triggering_model"]["change_percent"]
                        or not math.isclose(points, fit["change_percent"] * share, abs_tol=1e-10)):
                    raise ValueError(f"Inconsistent matched fit for {name}, {label}")
                put(name, f"model.{name}.main.{limit}.share", 100 * final, f"{100 * final:.1f}")
