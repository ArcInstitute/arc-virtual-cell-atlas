import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import scanpy as sc


def test_sample_concat_preserves_shared_gene_symbols(tmp_path):
    notebook = Path(__file__).resolve().parents[1] / "scBaseCount/tutorial-py.ipynb"
    cells = json.loads(notebook.read_text(encoding="utf-8"))["cells"]
    source = next(
        "".join(cell["source"])
        for cell in cells
        if "".join(cell["source"]).startswith("# read in the anndata for those samples")
    )
    genes = pd.Index(["ENSCJAG00000000001", "ENSCJAG00000000002"], name="gene_ids")
    first = sc.AnnData(
        X=np.array([[1, 2]]),
        obs=pd.DataFrame(index=["cell-a"]),
        var=pd.DataFrame({"gene_symbols": ["A", "B"], "sample_value": [1, 2]}, index=genes),
    )
    second = sc.AnnData(
        X=np.array([[4, 3]]),
        obs=pd.DataFrame(index=["cell-b"]),
        var=pd.DataFrame({"gene_symbols": ["B", "A"], "sample_value": [3, 4]}, index=genes[::-1]),
    )
    paths = [tmp_path / "first.h5ad", tmp_path / "second.h5ad"]
    first.write_h5ad(paths[0])
    second.write_h5ad(paths[1])
    scope = {
        "fs": SimpleNamespace(open=open),
        "sc": sc,
        "target_samples": pd.DataFrame({"file_path": paths}),
    }

    exec(source, scope)

    combined = scope["adata"]
    pd.testing.assert_frame_equal(combined.var, first.var[["gene_symbols"]])
    assert combined.obs_names.tolist() == ["cell-a", "cell-b"]
    np.testing.assert_array_equal(combined.X, [[1, 2], [3, 4]])
