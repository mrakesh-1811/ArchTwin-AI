
import gc
import json
import shutil
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent

MODELS = ROOT / "models"

BACKUPS = ROOT / "model_backups"

REPORTS = ROOT / "reports"

BACKUPS.mkdir(exist_ok=True)
REPORTS.mkdir(exist_ok=True)


TARGETS = [
    "department_energy_v3.pkl",
    "department_occupancy_v3.pkl"
]


def size_mib(path):

    return path.stat().st_size / (1024 ** 2)


def sample_input(model):

    count = int(model.n_features_in_)

    rng = np.random.default_rng(42)

    values = rng.normal(
        size=(100, count)
    )

    names = getattr(
        model,
        "feature_names_in_",
        None
    )

    if names is not None:

        return pd.DataFrame(
            values,
            columns=names
        )

    return values


def compress_model(filename):

    original = MODELS / filename

    candidate = MODELS / (
        filename + ".compressed.tmp"
    )

    backup = BACKUPS / filename

    if not original.exists():

        raise FileNotFoundError(original)

    print("\n" + "=" * 55)
    print("MODEL:", filename)
    print("=" * 55)

    original_size = size_mib(original)

    start = time.perf_counter()

    model = joblib.load(original)

    inputs = sample_input(model)

    before = model.predict(inputs)

    print(
        "Original size:",
        f"{original_size:.2f} MiB"
    )

    try:

        joblib.dump(
            model,
            candidate,
            compress=("zlib", 3)
        )

        compressed_size = size_mib(candidate)

        del model
        gc.collect()

        restored = joblib.load(candidate)

        after = restored.predict(inputs)

        identical = np.array_equal(
            before,
            after
        )

        del restored
        gc.collect()

        if not identical:

            raise RuntimeError(
                "Prediction verification failed. "
                "Original model preserved."
            )

        if compressed_size >= original_size:

            print(
                "[SKIP] Compression did not "
                "reduce file size."
            )

            return {
                "model": filename,
                "original_mib": round(
                    original_size, 2
                ),
                "final_mib": round(
                    original_size, 2
                ),
                "reduction_pct": 0,
                "prediction_check": True,
                "status": "unchanged"
            }

        if not backup.exists():

            shutil.copy2(
                original,
                backup
            )

        candidate.replace(original)

        final_size = size_mib(original)

        reduction = (
            1 - final_size / original_size
        ) * 100

        elapsed = (
            time.perf_counter() - start
        )

        print(
            "Compressed size:",
            f"{final_size:.2f} MiB"
        )

        print(
            "Storage reduction:",
            f"{reduction:.2f}%"
        )

        print(
            "[PASS] Sample predictions identical"
        )

        print("[OK] Original backup preserved")

        print(
            "Processing time:",
            f"{elapsed:.2f} seconds"
        )

        return {
            "model": filename,
            "original_mib": round(
                original_size, 2
            ),
            "final_mib": round(
                final_size, 2
            ),
            "reduction_pct": round(
                reduction, 2
            ),
            "prediction_check": True,
            "status": "compressed"
        }

    finally:

        if candidate.exists():

            candidate.unlink()


def main():

    print("=" * 55)
    print("ARCHTWIN AI V4.0")
    print("ML MODEL COMPRESSION ENGINE")
    print("=" * 55)

    results = []

    for filename in TARGETS:

        try:

            result = compress_model(filename)

            results.append(result)

        except Exception as error:

            print("[ERROR]", error)

            results.append({
                "model": filename,
                "status": "failed",
                "error": str(error)
            })

    successful = [
        row for row in results
        if row["status"] != "failed"
    ]

    original_total = sum(
        row["original_mib"]
        for row in successful
    )

    final_total = sum(
        row["final_mib"]
        for row in successful
    )

    reduction = (
        (1 - final_total / original_total) * 100
        if original_total > 0
        else 0
    )

    report = {
        "project": "ArchTwin AI",
        "version": "4.0",
        "compression": "joblib-zlib-level-3",
        "models": results,
        "original_total_mib": round(
            original_total, 2
        ),
        "final_total_mib": round(
            final_total, 2
        ),
        "total_reduction_pct": round(
            reduction, 2
        ),
        "verification": (
            "Exact prediction comparison "
            "on 100 generated input samples"
        )
    }

    output = REPORTS / "model_compression.json"

    output.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print("\n" + "=" * 55)
    print("COMPRESSION SUMMARY")
    print("=" * 55)

    print(
        "Original storage:",
        f"{original_total:.2f} MiB"
    )

    print(
        "Final storage:",
        f"{final_total:.2f} MiB"
    )

    print(
        "Storage reduction:",
        f"{reduction:.2f}%"
    )

    print("Report:", output)

    if len(successful) == len(TARGETS):

        print("MODEL OPTIMIZATION COMPLETE")

    else:

        print("OPTIMIZATION PARTIALLY FAILED")

        raise SystemExit(1)


if __name__ == "__main__":

    main()
