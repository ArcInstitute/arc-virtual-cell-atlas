import json
from pathlib import Path

import anndata as ad
import fsspec
import h5py
import pandas as pd
from scipy.sparse import csr_matrix


def test_streaming_reads_metadata_without_expression(tmp_path, monkeypatch):
    notebook = Path(__file__).resolve().parents[1] / "virtual-cell-challenge/tutorial-py.ipynb"
    code = [
        "".join(cell["source"])
        for cell in json.loads(notebook.read_text())["cells"]
        if cell["cell_type"] == "code"
    ]
    imports = next(source for source in code if "import gcsfs" in source)
    streaming = next(source for source in code if "with fs.open(train_adata_path" in source)
    source = "\n".join(line.removeprefix("# ") for line in streaming.splitlines())

    obs = pd.DataFrame(
        {
            "batch": pd.Categorical(["A", "A", "B"]),
            "target_gene": pd.Categorical(["control", "TP53", "TP53"]),
        },
        index=pd.Index(["cell1", "cell2", "cell3"], name="barcode"),
    )
    var = pd.DataFrame({"gene_id": ["ENSG000001", "ENSG000002"]}, index=["TP53", "ACTB"])
    path = tmp_path / "cells.h5ad"
    ad.AnnData(X=csr_matrix([[0, 2], [3, 0], [4, 5]]), obs=obs, var=var).write_h5ad(path)

    read = h5py.Dataset.__getitem__

    def read_metadata(dataset, key):
        assert dataset.name.split("/")[1] != "X", f"Unexpected read of {dataset.name}"
        return read(dataset, key)

    monkeypatch.setattr(h5py.Dataset, "__getitem__", read_metadata)
    scope = {"fs": fsspec.filesystem("file"), "train_adata_path": str(path)}
    exec(imports, scope)
    exec(source, scope)
    pd.testing.assert_frame_equal(scope["obs"], obs)
    pd.testing.assert_frame_equal(scope["var"], var)
