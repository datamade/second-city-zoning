"""
Download the latest zoning districts from the City of Chicago's ArcGIS server
and simplify them for the web map.

Writes data/chicago-zoning-simple.geojson.gz if the data has changed since the
latest GitHub release, which the weekly GitHub Action then publishes as a new
release. Netlify downloads the latest release's file when it builds the site.

Usage: python scripts/update_zoning_data.py
"""

import gzip
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

from esridump.dumper import EsriDumper
from shapely.geometry import mapping, shape

SOURCE_URL = (
    "https://gisapps.cityofchicago.org/arcgis/rest/services/"
    "ExternalApps/Zoning/MapServer/1"
)
SIMPLIFY_TOLERANCE = 0.00003
KEEP_FIELDS = ["zone_type", "zone_class", "ordinance_num"]

# Sanity checks, so a partial or broken download never reaches the live map.
# Chicago had 15,043 zoning districts in December 2026.
MIN_FEATURES = 12000

FILENAME = "chicago-zoning-simple.geojson.gz"
LATEST_RELEASE_URL = (
    "https://github.com/datamade/second-city-zoning/releases/latest/download/"
    + FILENAME
)
OUTPUT = Path(__file__).resolve().parent.parent / "data" / FILENAME


def download():
    return list(EsriDumper(SOURCE_URL))


def clean(features):
    cleaned = []
    for feature in features:
        properties = {k.lower(): v for k, v in feature["properties"].items()}
        geometry = feature.get("geometry")
        if geometry is None:
            continue

        simplified = shape(geometry).simplify(
            SIMPLIFY_TOLERANCE, preserve_topology=True
        )
        if simplified.is_empty:
            continue

        cleaned.append(
            {
                "type": "Feature",
                "properties": {field: properties.get(field) for field in KEEP_FIELDS},
                "geometry": mapping(simplified),
            }
        )

    # The server doesn't return features in a stable order, so sort them to
    # make the output (and the "has it changed?" comparison) deterministic.
    cleaned.sort(key=lambda f: json.dumps(f, sort_keys=True))
    return cleaned


def check(features):
    if len(features) < MIN_FEATURES:
        sys.exit(
            f"Only {len(features)} features after cleaning "
            f"(expected at least {MIN_FEATURES}). Not updating."
        )

    missing = [f for f in features if not f["properties"]["zone_class"]]
    if missing:
        sys.exit(f"{len(missing)} features have no zone_class. Not updating.")


def latest_release_features():
    """The features in the latest release, or None if there's no release yet."""
    try:
        with urllib.request.urlopen(LATEST_RELEASE_URL) as response:
            return json.loads(gzip.decompress(response.read()))["features"]
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


def normalize(features):
    """
    Put features in a comparable form: round-trip through JSON so tuples from
    shapely compare equal to lists, and skip features with no geometry.
    """
    features = json.loads(json.dumps(features))
    return sorted(
        json.dumps(f, sort_keys=True) for f in features if f.get("geometry")
    )


def set_output(name, value):
    """Pass a value to later steps when running in GitHub Actions."""
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"{name}={value}\n")


def main():
    print(f"Downloading {SOURCE_URL}")
    raw = download()
    print(f"Downloaded {len(raw)} features")

    features = clean(raw)
    check(features)
    set_output("feature_count", len(features))

    latest = latest_release_features()
    if latest is None:
        print("No release found. Treating the data as new.")
    elif normalize(latest) == normalize(features):
        print("No changes since the latest release. Nothing to do.")
        set_output("changed", "false")
        return

    collection = {"type": "FeatureCollection", "features": features}
    with gzip.open(OUTPUT, "wt", compresslevel=9) as f:
        json.dump(collection, f, separators=(",", ":"))
    print(f"Wrote {len(features)} features to {OUTPUT}")
    set_output("changed", "true")


if __name__ == "__main__":
    main()
