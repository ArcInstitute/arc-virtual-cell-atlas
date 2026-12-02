# Run from the repository root with the tutorial's R and Python dependencies.
# This smoke test accesses only one public metadata directory and one small H5AD.
args <- commandArgs(trailingOnly = TRUE)
notebook <- if (length(args)) args[[1]] else "scBaseCount/tutorial-R.ipynb"
cells <- jsonlite::fromJSON(notebook, simplifyVector = FALSE)$cells

run_cell <- function(first_line) {
  matches <- Filter(function(cell) {
    identical(cell$cell_type, "code") && length(cell$source) > 0L &&
      startsWith(cell$source[[1]], first_line)
  }, cells)
  stopifnot(length(matches) == 1L)
  eval(parse(text = paste(unlist(matches[[1]]$source), collapse = "")), envir = globalenv())
}

Sys.unsetenv("GOOGLE_APPLICATION_CREDENTIALS")
run_cell("# Load required libraries")
run_cell("# GCS bucket path")
run_cell("# which STARsolo feature type")
run_cell("# initialize GCS file system")
run_cell("# helper function")
run_cell("# function to read parquet files")

species <- "Arabidopsis_thaliana"
files <- get_parquet_files(
  file.path(gcs_base_path, "metadata"), file.path(feature_type, species), "sample_metadata.parquet"
)
stopifnot(nrow(files) == 1L, files$organism == species)
rows <- read_data(files$file_path[[1]], n = 2L)
stopifnot(identical(rows$srx_accession, c("SRX19498703", "SRX14437315")))
stopifnot(all(as.numeric(rows$obs_count) == c(2865, 15115)))
stopifnot(identical(rows, read_data(paste0("gs://", files$file_path[[1]]), n = 2L)))

run_cell("# example")
run_cell("# create a temp file")
run_cell("# Download the file")
run_cell("# read in anndata object")
stopifnot(adata$n_obs == 5906L, adata$n_vars == 31109L)
cat("Anonymous access read two public metadata rows and the 5,906-cell H5AD.\n")
