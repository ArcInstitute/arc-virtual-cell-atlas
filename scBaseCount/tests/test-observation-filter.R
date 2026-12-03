# Run from the repository root with the tutorial's R dependencies.
suppressPackageStartupMessages(library(dplyr))

args <- commandArgs(trailingOnly = TRUE)
notebook <- if (length(args)) args[[1]] else "scBaseCount/tutorial-R.ipynb"
cells <- jsonlite::fromJSON(notebook, simplifyVector = FALSE)$cells

run_cell <- function(prefix) {
  matches <- Filter(function(cell) {
    identical(cell$cell_type, "code") &&
      startsWith(paste(unlist(cell$source), collapse = ""), prefix)
  }, cells)
  stopifnot(length(matches) == 1L)
  source <- paste(unlist(matches[[1]]$source), collapse = "")
  eval(parse(text = source), envir = globalenv())
}

fixture <- tempfile(fileext = ".parquet")
observations <- data.frame(
  SRX_accession = c("SRX1", "SRX2", "SRX1", "SRX3"),
  umi_count_Unique = c(11L, 19L, 7L, 13L)
)
arrow::write_parquet(observations, fixture)

open_dataset <- function(file, format) {
  arrow::open_dataset(fixture, format = format)
}
collected_rows <- integer()
collect <- function(query) {
  rows <- dplyr::collect(query)
  collected_rows <<- c(collected_rows, nrow(rows))
  rows
}

run_cell("# function to read parquet files")
stopifnot(identical(read_data("obs_metadata.parquet", n = 2L), observations[1:2, ]))
collected_rows <- integer()

sample_metadata <- data.frame(organism = "Bos taurus", srx_accession = "SRX1")
obs_pq_files <- data.frame(organism = "Bos_taurus", file_path = "obs_metadata.parquet")
invisible(run_cell("# read the metadata files\ntarget_organisms"))
stopifnot(nrow(obs_metadata) == 2L, identical(obs_metadata$umi_count_Unique, c(11L, 7L)))
stopifnot(identical(collected_rows, 2L))
cat("Collected only the two selected observations and preserved their counts.\n")
