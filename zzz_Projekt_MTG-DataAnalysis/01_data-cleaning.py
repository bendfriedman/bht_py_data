import pandas as pd
import numpy as np
from pathlib import Path

RAW_DIR = Path(__file__).parent / "data" / "raw"
df = pd.read_json(RAW_DIR / "oracle-cards-20261124.jsonl.gz", lines=True, compression="gzip")

# print(df.columns.tolist())
# print(df.info())

print(df.head(2))


