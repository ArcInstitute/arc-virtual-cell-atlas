import json
from pathlib import Path

import pandas as pd
import pytest


@pytest.mark.parametrize(
    ("feature_type", "suffix"),
    [("GeneFull_Ex50pAS", "Unique"), ("Velocyto", "spliced")],
)
def test_count_summaries_use_the_selected_feature_type(feature_type, suffix):
    notebook = Path(__file__).resolve().parents[1] / "scBaseCount/tutorial-py.ipynb"
    cells = [
        "".join(cell["source"])
        for cell in json.loads(notebook.read_text(encoding="utf-8"))["cells"]
        if cell["cell_type"] == "code"
    ]
    metadata = pd.DataFrame(
        {
            "organism": ["Bos taurus"] * 2,
            "srx_accession": ["SRX1"] * 2,
            f"gene_count_{suffix}": [2, 4],
            f"umi_count_{suffix}": [6, 10],
        }
    )
    scope = {"obs_metadata": metadata}
    setup = next(cell for cell in cells if cell.startswith("# STARsolo feature type"))
    exec(setup.replace('"GeneFull_Ex50pAS"', repr(feature_type), 1), scope)

    for count_type, mean in [("gene", 3), ("umi", 8)]:
        summary = next(
            cell
            for cell in cells
            if cell.startswith(f"# distribution of {count_type} counts\n")
        )
        grouped_summary = next(
            cell
            for cell in cells
            if cell.startswith(f"# {count_type}_count distribution per sample\n")
        )
        assert eval(summary, scope)["mean"] == mean
        grouped = eval(grouped_summary, scope)
        assert grouped.loc[("Bos taurus", "SRX1"), "mean"] == mean
