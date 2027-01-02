"""Compare 12 random forests on the scikit-learn digits dataset, using one CPU thread."""
import hashlib
import json
import os
import platform
import sys
import time
from pathlib import Path

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"

import numpy as np
import scipy
import sklearn
from sklearn.datasets import load_digits
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold


def digest(data):
    return hashlib.sha256(data).hexdigest()


def emit(**event):
    print("SWEEP " + json.dumps(event, separators=(",", ":")), flush=True)


def main(numbers):
    x, y = load_digits(return_X_y=True)
    settings = [(depth, count) for depth in (5, 8, 12, None) for count in (4, 8, 16)]
    assert len(y) == 1797
    splits = []
    for seed in (42, 43):
        folds = StratifiedKFold(5, shuffle=True, random_state=seed)
        splits.extend(folds.split(x, y))
    emit(event="environment", python=platform.python_version(), numpy=np.__version__,
         sklearn=sklearn.__version__, scipy=scipy.__version__, data=digest(x.astype("<f8").tobytes()
         + y.astype("u1").tobytes()), program=digest(Path(__file__).read_bytes()),
         folds=digest(b"".join(test.astype("<i4").tobytes() for _, test in splits)))
    for number in numbers:
        depth, features = settings[number - 1]
        predictions = np.empty((2, len(y)), dtype="u1")
        start = time.time_ns()
        for i, (train, test) in enumerate(splits):
            model = RandomForestClassifier(
                n_estimators=400, max_depth=depth, max_features=features,
                random_state=2027 + i, n_jobs=1,
            )
            model.fit(x[train], y[train])
            predictions[i // 5, test] = model.predict(x[test])
        finish = time.time_ns()
        for i, row in enumerate(predictions):
            emit(event="predictions", trial=number, repeat=i + 1, digits="".join(map(str, row)))
        emit(event="result", trial=number, depth=depth, features=features, trees=400,
             correct=int((predictions == y).sum()), total=predictions.size,
             prediction_hash=digest(predictions.tobytes()), start_ns=start, end_ns=finish)
    emit(event="done", trials=numbers)


if __name__ == "__main__":
    main([int(n) for n in sys.argv[1:]] or list(range(1, 13)))
