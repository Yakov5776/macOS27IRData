"""Check the archived banks, decoded presets, and optional SOFA exports in place."""
import argparse
import hashlib
import json
import plistlib
from pathlib import Path

from apple_formats import IR, json_value, parameter_groups

ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_relationships(banks):
    general = banks["HRIR_General"]
    movie = banks["HRIR_Movie"]
    require(general.count == movie.count == 2842, "HRIR record count")
    for key in ("Dimensions", "TriangulationData", "ExtendedMetadata"):
        require(general.metadata[key] == movie.metadata[key], f"HRIR {key} differs")
    for i in range(general.count):
        require(general.record(i)[0] == movie.record(i)[0], f"HRIR coordinate {i} differs")

    general = banks["BRIR_General_2026"]
    apac = banks["BRIR_APAC_BCM"]
    require(general.raw == apac.raw, "General and APAC_BCM early banks differ")
    require(hashlib.sha256(general.raw).hexdigest() ==
            "dd500038564afe129ad76ea371e06dadce5800a99680f5c2caaf1d0f2dc43ad3",
            "Unexpected early-bank digest")
    general = banks["Reverb_General_2026"]
    apac = banks["Reverb_APAC_BCM"]
    require(general.record(0, "raw")[1] != apac.record(0, "raw")[1],
            "Expected distinct General and APAC_BCM late coefficients")


def check_sofa(ir, records):
    import numpy as np
    from netCDF4 import Dataset

    path = ROOT / "sofa" / (ir.path.stem + ".sofa")
    coords, taps, delays = map(np.asarray, zip(*records))
    positions = np.ones((ir.count, 3))
    positions[:, 0] = (-coords[:, ir.axes.index("Azimuth")]) % 360
    positions[:, 1] = coords[:, ir.axes.index("Elevation")] if "Elevation" in ir.axes else 0
    with Dataset(path) as ds:
        require(ds.AppleSourceSHA256 == hashlib.sha256(ir.raw).hexdigest(), f"{path.name} source hash")
        require(ds.AppleScaling == "renderer", f"{path.name} scaling")
        require(json.loads(ds.AppleMetadataJSON) == json_value(ir.metadata), f"{path.name} metadata")
        require(json.loads(ds.AppleAxisNames) == ir.axes, f"{path.name} axes")
        for field, expected in {
            "AppleCoordinates": coords, "AppleStoredDelay": delays, "Data.IR": taps,
            "Data.Delay": np.zeros_like(delays) if ir.user.get("DelayBakedInCoeffs") else delays,
            "SourcePosition": positions, "Data.SamplingRate": [ir.rate],
        }.items():
            np.testing.assert_array_equal(ds[field][:], expected, err_msg=f"{path.name} {field}")


def verify(with_sofa):
    banks = {}
    for path in sorted(ROOT.glob("*.ir")):
        ir = IR(path)
        banks[path.stem] = ir
        if with_sofa:
            check_sofa(ir, [ir.record(i, "renderer") for i in range(ir.count)])
        else:
            for i in range(ir.count):
                ir.record(i, "renderer")
    require(len(banks) == 11, "Expected eleven IR banks")
    check_relationships(banks)

    presets = sorted((ROOT / "presets").glob("*.aupreset"))
    require(len(presets) == 8, "Expected eight presets")
    for path in presets:
        raw = path.read_bytes()
        plist = plistlib.loads(raw)
        expected = {
            "source": path.relative_to(ROOT).as_posix(),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "plist": json_value(plist),
            "parameter_groups": parameter_groups(plist["data"]),
        }
        archived = json.loads((ROOT / "research" / (path.stem + ".json")).read_text())
        # JSON object keys, including numeric AU parameter IDs, are strings.
        require(json.loads(json.dumps(expected)) == archived, f"{path.name} decoded JSON differs")
    print("Verified 11 IR banks, bank comparisons, and 8 preset decodes" +
          (", including 11 SOFA exports." if with_sofa else "."))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sofa", action="store_true", help="also compare the archived SOFA exports")
    verify(parser.parse_args().sofa)
