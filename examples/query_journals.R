#!/usr/bin/env Rscript
# Query the 7,500-record biomedical open-access journal dataset with base R.
# No packages required (no tidyverse, no data.table).
#
# Usage:
#   Rscript examples/query_journals.R --specialty biostatistics --limit 5
#   Rscript examples/query_journals.R --no-apc --country BR --limit 10
#   Rscript examples/query_journals.R --query "3d printing"
#   Rscript examples/query_journals.R --specialty 医学 --no-apc
#
# Matching rules mirror examples/query_journals.py:
#   * --specialty accepts a subject slug or an English/Chinese label.
#   * --no-apc keeps only journals explicitly recorded with apc_status = "no_apc";
#     unknown APC status is excluded.
#   * --country is an ISO 3166-1 alpha-2 code.
#   * --query is a case-insensitive substring of the title.
# Results are sorted by title, never by a citation or quality metric.

args_all <- commandArgs(trailingOnly = FALSE)
file_arg <- grep("^--file=", args_all, value = TRUE)
script_dir <- if (length(file_arg) > 0) {
  dirname(normalizePath(sub("^--file=", "", file_arg[[1]])))
} else {
  getwd()
}

data_path <- file.path(dirname(script_dir), "data", "biomedical_oa_journals_7500.csv")
if (!file.exists(data_path)) {
  stop("Cannot find ", data_path, ". Run this script from the repository clone.")
}

# --- Minimal argument parser (base R only) -----------------------------------
argv <- commandArgs(trailingOnly = TRUE)
opts <- list(specialty = NULL, no_apc = FALSE, country = NULL,
             query = NULL, limit = 20L)
i <- 1L
while (i <= length(argv)) {
  token <- argv[[i]]
  if (token == "--no-apc") {
    opts$no_apc <- TRUE
    i <- i + 1L
    next
  }
  if (grepl("^--(specialty|country|query|limit)=", token)) {
    key <- sub("^--([^=]+)=.*$", "\\1", token)
    value <- sub("^--[^=]+=", "", token)
  } else if (grepl("^--(specialty|country|query|limit)$", token)) {
    if (i == length(argv)) stop("Missing value for ", token)
    key <- sub("^--", "", token)
    value <- argv[[i + 1L]]
    i <- i + 1L
  } else {
    stop("Unknown argument: ", token)
  }
  if (key == "limit") {
    value <- as.integer(value)
    if (is.na(value) || value < 0L) stop("--limit must be 0 or greater")
  }
  opts[[key]] <- value
  i <- i + 1L
}

# --- Load data without factor conversion -------------------------------------
journals <- read.csv(data_path, stringsAsFactors = FALSE, check.names = FALSE,
                     encoding = "UTF-8")
stopifnot(nrow(journals) == 7500L)

subjects <- read.csv(file.path(dirname(script_dir), "data", "specialties_41.csv"),
                     stringsAsFactors = FALSE, check.names = FALSE,
                     encoding = "UTF-8")

# Resolve a specialty slug, English label or Chinese label to a slug.
if (!is.null(opts$specialty)) {
  needle <- tolower(trimws(opts$specialty))
  hit <- subjects$specialty_slug[tolower(subjects$specialty_slug) == needle |
                                 tolower(subjects$specialty) == needle |
                                 tolower(subjects$specialty_zh) == needle]
  if (length(hit) == 0L) {
    stop("Unknown specialty '", opts$specialty, "'. Valid slugs: ",
         paste(sort(subjects$specialty_slug), collapse = ", "))
  }
  opts$specialty <- hit[[1]]
}

keep <- rep(TRUE, nrow(journals))

if (!is.null(opts$specialty)) {
  # A journal may belong to several subjects; split the pipe-joined column.
  keep <- keep & vapply(
    strsplit(journals$all_specialty_slugs, "|", fixed = TRUE),
    function(slugs) opts$specialty %in% slugs,
    logical(1)
  )
}
if (isTRUE(opts$no_apc)) {
  keep <- keep & journals$apc_status == "no_apc"
}
if (!is.null(opts$country)) {
  keep <- keep & toupper(journals$country) == toupper(opts$country)
}
if (!is.null(opts$query)) {
  keep <- keep & grepl(tolower(opts$query), tolower(journals$title), fixed = TRUE)
}

result <- journals[keep, , drop = FALSE]
result <- result[order(tolower(result$title)), , drop = FALSE]
total <- nrow(result)
if (opts$limit > 0L) result <- utils::head(result, opts$limit)

cat(sprintf("Matched %d journals; showing %d. Source: DOAJ + OpenAlex open metadata.\n\n",
            total, nrow(result)))

# --- Plain-text output --------------------------------------------------------
for (i in seq_len(nrow(result))) {
  row <- result[i, ]
  issn <- paste(c(
    if (!is.na(row$issn) && nzchar(row$issn)) paste("ISSN", row$issn),
    if (!is.na(row$eissn) && nzchar(row$eissn)) paste("eISSN", row$eissn)
  ), collapse = " / ")
  if (!nzchar(issn)) issn <- "ISSN not assigned"
  apc <- switch(row$apc_status,
                no_apc = "No APC (explicitly recorded)",
                apc = "APC applies",
                "APC not recorded")
  cat(row$title, "\n", sep = "")
  cat("  ", issn, " | ",
      ifelse(nzchar(row$publisher), row$publisher, "Publisher not listed"),
      " | ", row$country, "\n", sep = "")
  cat("  Specialty: ", gsub("|", ", ", row$all_specialties, fixed = TRUE), "\n", sep = "")
  cat("  ", apc, " | Licence: ", row$license,
      " | OpenAlex works: ", row$works_count, "\n", sep = "")
  cat("  ZH: ", row$jikeyan_zh_url, "\n", sep = "")
  cat("  EN: ", row$jikeyan_global_en_url, "\n\n", sep = "")
}
