# Helper functions for Calls for Service day analysis
# Load in notebooks with: source(here("src","helpers.R"))

library(dplyr)
library(lubridate)
library(ggplot2)

#' Add local-time features to a calls-for-service style dataset
#'
#' @param df A data frame containing a UTC date-time column.
#' @param time_col Character. Name of the column (default "CreateDatetime").
#'   Expected format like "2026/09/24 20:45:49+00".
#' @param tz Character. Target time zone (default "America/Los_Angeles").
#' @return The data frame with added columns: `datetime` (POSIXct, local time),
#'   `date`, `hour`, `weekday` (ordered factor, Mon first), `month`, `year`.
#'   Rows with unparseable timestamps get NA in these columns.
add_time_features <- function(df, time_col = "CreateDatetime",
                              tz = "America/Los_Angeles") {
  df %>%
    mutate(
      datetime = ymd_hms(.data[[time_col]], tz = "UTC") %>% with_tz(tz),
      date     = as_date(datetime),
      hour     = hour(datetime),
      weekday  = wday(datetime, label = TRUE, week_start = 1),
      month    = month(datetime, label = TRUE),
      year     = year(datetime)
    )
}

#' Collapse rare call types into "Other"
#'
#' @param x Character vector of call types.
#' @param top_n Integer. Number of most frequent categories to keep.
#' @return Character vector where all but the `top_n` most frequent
#'   categories are replaced with "Other".
collapse_call_types <- function(x, top_n = 8) {
  keep <- names(sort(table(x), decreasing = TRUE))[seq_len(min(top_n, length(unique(x))))]
  ifelse(x %in% keep, x, "Other")
}

#' Count records by one or more grouping variables
#'
#' @param df A data frame.
#' @param ... Unquoted column names to group by.
#' @return A tibble with the grouping columns and a count column `n`.
count_by <- function(df, ...) {
  df %>% count(..., name = "n")
}

#' Plot a heatmap of counts by hour and weekday
#'
#' @param df A data frame with columns `hour`, `weekday`, and `n`.
#' @param title Character. Plot title.
#' @return A ggplot object.
plot_hour_heatmap <- function(df, title = "") {
  ggplot(df, aes(x = hour, y = weekday, fill = n)) +
    geom_tile() +
    scale_fill_viridis_c() +
    labs(title = title, x = "Hour of day", y = NULL, fill = "Count") +
    theme_minimal()
}

