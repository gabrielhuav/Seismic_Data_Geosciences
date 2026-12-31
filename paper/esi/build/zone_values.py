"""Exploratory geographical and calendar checks, added after the main results."""
import json
from datetime import date

HS, GC, QT, US, NZ = "scsn-hs2011", "scsn-gc2025", "scedc-qtm", "comcat-global", "geonet-nz"
NAMES = {HS: "HS2011", GC: "GC2025", QT: "QTM", US: "ComCat", NZ: "GeoNet"}


def load(model, name="zone_sensitivity"):
    return json.loads((model / "results" / "added" / (name + ".json")).read_text(encoding="utf-8"))


def durations(row):
    edges = row["blocks"]["edges_days"]
    assert len(edges) == 21
    return [b - a for a, b in zip(edges, edges[1:])]


def units(score):
    return f"{abs(score['total']):.0f} ± {score['dispersion']:.0f}"


def gain(score):
    sign = "−" if score["total"] < 0 else "+"
    return sign + units(score) + ("*" if score["position"] == "below" else "")


def collect(values, model):
    info = load(model, "catalogue_regimes")
    nz, us = info["geonet"], info["comcat"]
    mx = us["usgs_mx"]
    assert not mx["fit"]["id_and_time_n"]
    assert nz["score"]["later_n"] == nz["score"]["later_since_2012_n"]
    vals = {"mx.n": mx["n"], "mx.both": mx["full"]["id_and_time_n"],
            "mx.main": mx["main"]["id_and_time_n"], "mx.later": mx["later"]["comcat_n"],
            "nz.depth": f"{nz['depth']['operator_assigned_percent']:.1f}",
            "us.depth": f"{us['depth']['exact_percent']:.1f}", "nz.later": nz["score"]["later_n"],
            "nz.split": date.fromisoformat(nz["score"]["split_utc"][:10]).strftime("%d %B %Y")}
    for region, names in (("all", ("before", "after", "short")), ("remainder", ("rest0", "rest1")),
                          ("north_east", ("ne0", "ne1"))):
        for name, span in zip(names, ("1987-2011", "2012-2025", "1988-2011")):
            vals["nz." + name] = f"{nz['medians']['3.0'][region][span]:g}"
    values.update({"reg." + k: f"{v:,}" if isinstance(v, int) and v >= 10000 else str(v) for k, v in vals.items()})

    data = load(model)
    base, fits, draws = data["catalogues"], data["refits"], data["random_controls"]
    for row in base.values():
        assert all(row[t]["position"] == row["equal_duration"][t]["position"] for t in "GSF")
    width = [w for row in base.values() for w in durations(row)]
    z = {"min": f"{min(width):.2f}", "max": f"{max(width):.1f}",
         "hs.worst": base[HS]["worst_events"], "hs.later": base[HS]["later_events"]}
    for key, cat, zone in (("hs", HS, "hector_30"), ("geo", HS, "geothermal"),
                           ("gc", GC, "south_32_6"), ("south", HS, "south_32_6")):
        part = base[cat]["zones"][zone]
        z[key + ".n"] = part["events"]
        z[key + ".p"] = f"{part['events_percent']:.1f}"
        z[key + ".d"] = f"{part['D_percent']:.1f}"
        z[key + ".w"] = part["worst"]
    for key, fit in (("hs", fits["hector_30"]), ("gc", fits["gc_north"]),
                     ("fixed", fits["gc_north"]["original_smoothing"]), ("nz", fits["darfield"]),
                     ("20", fits["local_hector_20"]), ("30", fits["local_hector_30"]),
                     ("40", fits["local_hector_40"])):
        z[key + ".loss"] = units(fit["G"])
        assert fit["G"]["total"] < 0
        if key.isdigit():
            assert all(fit[t]["position"] == "within" for t in "GSF")
        else:
            assert fit["G"]["position"] == "below"
    assert data["hs_north"]["S"]["position"] == "below"
    z["north.s"] = units(data["hs_north"]["S"])
    assert len(draws) == 10 and all(r["G"]["position"] == "below" for r in draws)
    for label, func in (("lo", min), ("hi", max)):
        z["rows." + label] = func(r["local_rows_removed"] for r in draws)
        z["ratio." + label] = f"{func(-r['G']['ratio'] for r in draws):.2f}"
        z["fixed." + label] = f"{func(-r.get('original_smoothing', r)['G']['ratio'] for r in draws):.2f}"
    for key, name, year in (("kaik", NZ, "2016"), ("kerm", NZ, "2020"), ("cape", NZ, "2021"),
                            ("ridge", GC, "2019"), ("mayor", HS, "2010")):
        matched, = (v for v in base[name]["largest_prior"] if v["utc"].startswith(year))
        z[key + ".events"] = f"{matched['events_percent']:.1f}"
        z[key + ".rate"] = f"{matched['D_percent']:.1f}".replace("-", "−")
        assert (matched["D"] > 0) == (name == HS)
    for k in ("20", "30", "40"):
        equal = fits["local_hector_" + k]["equal_duration"]
        z[k + ".time"] = units(equal["G"])
    assert fits["local_hector_30"]["equal_duration"]["G"]["position"] == "below"
    assert fits["local_hector_20"]["equal_duration"]["F"]["position"] == "below"
    triple = fits["local_hector_30_north"]
    for metric in "GSF":
        score = triple[metric]
        assert score["position"] == "below"
        z["triple." + metric] = f"−{abs(score['total']):.1f} ± {score['dispersion']:.1f}"
    for cat in (HS, GC, QT, US, NZ):
        assert data["whole_sample_refits"][cat]["G"]["position"] == "below"
    z["triple.n"] = f"{triple['events']:,}"
    z["triple.later"] = str(triple["later_events"])
    values.update({"zones." + k: str(v) for k, v in z.items()})


def zones(table, model):
    cats = load(model)["catalogues"]
    rows = []

    def add(name, label, part):
        full = cats[name]
        rows.append([NAMES[name], label, f"{part['events']:,}", f"{part['events_percent']:.1f}",
                     f"{part['D_percent']:.1f}".replace("-", "−"), f"{part['worst']}/{full['worst_events']}"])

    for name, label, key in ((HS, "Hector Mine, 30 km", "hector_30"), (HS, "South", "south_32_6"),
                             (HS, "Coso and Salton", "geothermal"), (GC, "South", "south_32_6"),
                             (GC, "Coso and Salton", "geothermal"), (NZ, "Darfield, 128.5 km", "darfield")):
        add(name, label, cats[name]["zones"][key])
    for name, label, day in ((HS, "Hector Mine", "1999-10-16"), (GC, "El Mayor", "2010-04-04"),
                             (QT, "El Mayor", "2010-04-04"), (US, "Tohoku", "2011-03-11"),
                             (NZ, "Darfield", "2010-09-03"), (NZ, "5 February 1995", "1995-02-05")):
        shock, = (p for p in cats[name]["largest"] if p["utc"].startswith(day) and p["magnitude"] >= 7)
        add(name, "Fit, " + label, shock)
    names = {(NZ, "2016"): "Kaikōura", (NZ, "2020"): "Kermadec", (NZ, "2021"): "East Cape",
             (NZ, "2010"): "Darfield", (NZ, "2009"): "Dusky Sound", (GC, "1992"): "Landers",
             (GC, "2019"): "Ridgecrest", (GC, "2010"): "El Mayor", (HS, "2010"): "El Mayor"}
    for scope, key in (("Prior", "largest_prior"), ("All", "largest_whole")):
        for (name, year), label in names.items():
            shock, = (p for p in cats[name][key] if p["utc"].startswith(year))
            add(name, scope + ", " + label + " " + year, shock)
        add(NZ, scope + ", unassigned", cats[NZ]["unassigned_" + key.split("_")[1]])
    kai = cats[NZ]["kaikoura"]
    notes = [
        "The rate term sums the log rate under the 300-day law minus the log rate under the complete law at later events. Rate divides the signed sum in the zone by the catalogue sum. A negative share favours the 300-day law locally. Share refers to events. Worst counts events in the zone among the one per cent with the lowest differences, rounding the group size up.",
        "The first six selections can overlap. Closed discs are centred at 34.59° N, 116.27° W and 43.52731° S, 172.16794° E. South means strictly south of 32.6° N. The Coso and Salton Sea–Brawley boxes span 35.90 to 36.20° N, 118.00 to 117.60° W and 32.85 to 33.35° N, 115.80 to 115.35° W. They include the south and west edges.",
        f"The Darfield disc contains the epicentre of the 2016 Kaikōura earthquake, {kai['darfield_distance_km']:.1f} km from its centre. Of the {cats[NZ]['zones']['darfield']['events']} later events in this disc, {kai['darfield_strictly_after']} occurred strictly after that earthquake.",
        "Fit shows selected centres among the five largest earthquakes of the fitting period. Prior and All use the same five largest earthquakes of the whole sample. For Prior, first exclude centres that did not occur strictly before the event. For each list assign each later event at most once to the nearest eligible centre in units of rupture length, up to two lengths. Length in km is 10 raised to 0.59 times magnitude minus 2.44. Break ties by larger magnitude, then catalogue order. El Mayor denotes El Mayor–Cucapah. All can include the centre itself and earlier events. These are retrospective locations, not parent assignments. Online Resource 6 gives full lists and unassigned counts in research/triggering_limits/results/added/zone_sensitivity.json."]
    return "# Geographical concentration of losses\n\n" + table(
        "Location of the later events and of the loss in the rate term at 300 days. Main samples and smoothing, limits matched. Zones chosen after inspection on 30 December 2026", "zones",
        ["Catalogue", "Zone", "Events", "Share (%)", "Rate (%)", "Worst"], rows, [25, 52, 20, 23, 23, 23], notes)


def refits(table, model, smoothings):
    z = load(model)
    b, r = z["catalogues"], z["refits"]
    rows = []

    def add(label, item, include_fixed=True):
        for fixed in (False, True):
            if fixed and not (include_fixed and "original_smoothing" in item):
                continue
            fit = item["original_smoothing"] if fixed else item
            neighbours, minimum = smoothings[fit["smoothing"]]
            scores = [gain(record[k]).replace(" ", "") for record in (fit, fit["equal_duration"]) for k in "GSF"]
            if any(record[k]["position"] not in ("below", "within") for record in (fit, fit["equal_duration"]) for k in "GSF"):
                raise ValueError("Unexpected score position for " + label)
            rows.append([label + (", fixed" if fixed else ""), f"{item['events']:,}", f"{item['later_events']:,}",
                         f"{neighbours}/{minimum:g}", *scores])

    recovery = z["recovery_summary"]
    assert recovery["positions_changed"] == 0 and recovery["comparisons"] == 28
    add("HS, all", b[HS])
    add("HS, local", z["regional_control"])
    add("HS, 30 km", r["hector_30"])
    for rad in (20, 30, 40):
        add(f"Local, {rad} km", r[f"local_hector_{rad}"])
    add("HS, north", z["hs_north"])
    add("Local, north", r["local_north"])
    add("HS, N, 30 km", r["hector_30_north"])
    for rad in (20, 30, 40):
        add(f"Local, N, {rad} km", r[f"local_hector_{rad}_north"])
    add("GC, north", r["gc_north"])
    add("NZ, Darfield", r["darfield"])
    add("NZ, rounded", z["darfield_rounded"])
    for name, label in zip((HS, GC, QT, US, NZ), ("HS", "GC", "QTM", "ComCat", "NZ")):
        add(label + ", five", z["whole_sample_refits"][name])
    for draw in z["random_controls"]:
        add(f"Local, draw {draw['draw']}", draw, False)
    notes = [
        "HS, GC and NZ denote HS2011, GC2025 and GeoNet. Local excludes regional events in HS2011. Radii exclude a disc around Hector Mine. North or N excludes events south of 32.6° N. In GeoNet exclude a disc of 128.5 km around Darfield, also with centre rounded to 43.53° S, 172.17° E. Five excludes the union of discs of two rupture lengths around the five largest events of the whole main sample. See @tbl:zones for definitions.",
        "Remove sources and targets in both periods before reducing repeated locations. Recompute the span and its 70 % split. Integrate over the whole sphere. These are sample checks, without a spatial mask in the law. Choose smoothing again on the first 70 % of time except in the original and fixed rows, which keep the original choice. k/h gives the number of neighbours and minimum width in km. Fixed alternatives for the random draws are in Online Resource 6.",
        "Draws exclude regional events and randomly selected occupied cells of 0.05° in HS2011. Round coordinates to the nearest cell centre, ties to even. Sample cells without replacement to remove at least as many local rows as in the box from 33.90 to 34.90° N, 116.95 to 116.00° W, allowing up to 5 % extra. These dispersed removals do not match the disc in shape, event count or activity. They give no significance test.",
        "Total and Later count retained events. G, S and F give gain ± dispersion for 20 blocks with nearly equal counts (n) or equal durations (t). An asterisk means below the band before rounding. All other scores are within it. The partition changes the dispersion but leaves the fitted laws and totals unchanged. Both laws are refitted for each selection. Zones and controls were chosen after inspecting results.",
        f"In Online Resource 6 the CPU check uses archived log ratios and background shares to recompute integrals and scores. The deep check also reconstructs rates and background probabilities at fixed fitted parameters. Neither repeats optimisation. For earlier exclusions with only block sums on file, we reconstructed the event log ratios at the stored parameters and checked the resulting scores against those originally saved. Both partitions use the same event vector. Across {recovery['comparisons']} such comparisons the largest absolute changes were {recovery['max_block_D']:.3f} for a block sum of log ratios, {recovery['max_total']:.3f} for a total and {recovery['max_dispersion']:.3f} for a dispersion. No position changed with the original partition."]
    return table("Matched 300-day limit after geographical exclusions at the main magnitude thresholds. Exploratory refits on 30 December 2026", "zone-refits",
                 ["Selection", "Total", "Later", "k/h", "G (n)", "S (n)", "F (n)", "G (t)", "S (t)", "F (t)"], rows,
                 [30, 14, 13, 10, 17, 17, 17, 17, 17, 17], notes)


def duration(table, model):
    rows = []
    for name, item in load(model)["catalogues"].items():
        widths = durations(item)
        equal = item["equal_duration"]
        rows.append([NAMES[name], f"{min(widths):.2f}", f"{max(widths):.2f}", f"{durations(equal)[0]:.2f}",
                     *(gain(equal[k]) for k in "GSF")])
    return table("Time spans of 20 blocks in days and scores with blocks of equal duration for the matched 300-day limit. Main samples and smoothing, added on 30 December 2026", "duration",
                 ["Catalogue", "Min", "Max", "Equal", "G", "S", "F"], rows, [24, 17, 17, 18, 31, 31, 31],
                 ["Min and Max give the shortest and longest spans with nearly equal numbers of later events. Equal gives the common span for equal durations. Entries give gain ± dispersion with equal durations. An asterisk marks a gain below the band. Other gains are within it. Changing the partition leaves the totals unchanged apart from rounding. It need not preserve the dispersion."])
