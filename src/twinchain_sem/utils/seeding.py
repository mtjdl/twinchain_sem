import os
import random
from typing import Mapping, Any

import numpy as np
import yaml


def load_seeds(path: str) -> Mapping[str, int]:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def apply_basic_seeds(seed_map: Mapping[str, Any]) -> None:
    py_seed = int(seed_map.get("python", 0))
    np_seed = int(seed_map.get("numpy", py_seed))
    random.seed(py_seed)
    np.random.seed(np_seed)
    os.environ["PYTHONHASHSEED"] = str(py_seed)