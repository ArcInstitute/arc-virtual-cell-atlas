import json
from pathlib import Path

import anndata as ad
import numpy as np
import pandas as pd


def test_sample_metadata_join_preserves_cell_barcodes():
    notebook_path = Path(__file__).resolve().parents[1] / "scBaseCount/tutorial-py.ipynb"
    cells = json.loads(notebook_path.read_text(encoding="utf-8"))["cells"]
    source = next(
        "".join(cell["source"])
        for cell in cells
        if "".join(cell["source"]).startswith("# add per-sample metadata")
    )
    barcodes = pd.Index(["AAAC", "CCGT", "GTTA"], name="barcode")
    adata = ad.AnnData(
        X=np.array([[1], [2], [3]]),
        obs=pd.DataFrame({"SRX_accession": ["SRX1", "SRX2", "SRX1"]}, index=barcodes),
    )
    target_samples = pd.DataFrame(
        {"srx_accession": ["SRX2", "SRX1"], "tissue": ["lung", "brain"]},
    )

    for _ in range(2):
        exec(source, {"adata": adata, "target_samples": target_samples})

        pd.testing.assert_index_equal(adata.obs_names, barcodes)
        assert adata.obs["tissue"].tolist() == ["brain", "lung", "brain"]
        np.testing.assert_array_equal(adata.X[:, 0], [1, 2, 3])
