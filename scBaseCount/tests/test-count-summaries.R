# Run from the repository root with the tutorial's R dependencies.
suppressPackageStartupMessages(library(dplyr))

cells <- jsonlite::fromJSON("scBaseCount/tutorial-R.ipynb", simplifyVector = FALSE)$cells
sources <- vapply(
  Filter(function(cell) identical(cell$cell_type, "code"), cells),
  function(cell) paste(unlist(cell$source), collapse = ""),
  character(1)
)

get_cell <- function(prefix) {
  matches <- sources[startsWith(sources, prefix)]
  stopifnot(length(matches) == 1L)
  matches[[1]]
}

check_feature <- function(feature, suffix) {
  obs_metadata <- data.frame(organism = rep("Bos taurus", 2))
  obs_metadata[[paste0("gene_count_", suffix)]] <- c(2L, 4L)
  obs_metadata[[paste0("umi_count_", suffix)]] <- c(6L, 10L)
  setup <- get_cell("# which STARsolo feature type")
  eval(parse(text = sub("GeneFull_Ex50pAS", feature, setup, fixed = TRUE)))

  for (count_type in c("gene", "umi")) {
    expected <- if (count_type == "gene") 3 else 8
    summary <- eval(parse(text = get_cell(paste0("# ", count_type, " count"))))
    grouped <- eval(parse(text = get_cell(paste0("# summarize ", count_type, " counts per organism\n"))))
    stopifnot(summary[["Mean"]] == expected, grouped$mean == expected)
  }

  gcs_base_path <- "gs://bucket/scbasecount"
  invisible(eval(parse(text = get_cell("# example\n"))))
  stopifnot(infile ==
    file.path(gcs_base_path, "h5ad", feature, "Arabidopsis_thaliana/SRX16110574.h5ad"))
  cat(feature, "summaries and H5AD path verified\n")
}

check_feature("GeneFull_Ex50pAS", "Unique")
check_feature("Velocyto", "spliced")
