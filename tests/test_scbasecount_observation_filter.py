import json
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.parquet as pq
import pytest


@pytest.mark.parametrize(
    ("accessions", "expected_counts"),
    [(["SRX1"], [1, 3]), ([None], [4]), (["SRX1", float("nan")], [1, 3, 4])],
)
def test_sample_filter_runs_before_observations_are_converted_to_pandas(tmp_path, accessions, expected_counts):
    notebook = Path(__file__).resolve().parents[1] / "scBaseCount/tutorial-py.ipynb"
    cells = json.loads(notebook.read_text(encoding="utf-8"))["cells"]
    source = next(
        "".join(cell["source"])
        for cell in cells
        if "".join(cell["source"]).startswith("# read in the obs metadata\n")
    )
    parquet_file = tmp_path / "obs_metadata.parquet"
    pq.write_table(
        pa.table({"SRX_accession": ["SRX1", "SRX2", "SRX1", None], "umi_count_Unique": [1, 2, 3, 4]}),
        parquet_file,
    )
    rows_before_pandas = []

    def dataset(*args, **kwargs):
        parquet = ds.dataset(*args, **kwargs)

        def to_table(**kwargs):
            table = parquet.to_table(**kwargs)
            rows_before_pandas.append(table.num_rows)
            return table

        return SimpleNamespace(to_table=to_table)

    namespace = {
        "ds": SimpleNamespace(dataset=dataset, field=ds.field),
        "fs": None,
        "pa": pa,
        "pd": pd,
        "target_obs_files": pd.DataFrame({"file_path": [str(parquet_file)]}),
        "target_samples": pd.DataFrame({"srx_accession": pd.Series(accessions, dtype=object), "organism": "Ovis aries"}),
    }
    exec(source, namespace)

    assert sorted(namespace["obs_metadata"]["umi_count_Unique"]) == expected_counts
    assert rows_before_pandas == [len(expected_counts)]
