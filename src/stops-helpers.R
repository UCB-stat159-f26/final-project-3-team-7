library(dplyr)
library(lubridate)

#' Add local-time features to the stop dataset
#'
#' Stop data records the date and time separately, already in local time
#' (unlike calls for service, which are in UTC).
#'
#' @param df A data frame of stops.
#' @param date_col Character. Date column (default "StopDate", e.g. "01/22/2024").
#' @param time_col Character. Time column (default "StopTime", e.g. "08:15" or "08:15:00").
#' @param tz Character. Time zone of the recorded times (default "America/Los_Angeles").
#' @return The data frame with added columns: `datetime` (POSIXct), `date`,
#'   `hour`, `weekday` (ordered factor, Mon first), `month`, `year`.
#'   Rows with unparseable date/time get NA in these columns.
add_stop_time_features <- function(df, date_col = "StopDate", time_col = "StopTime",
                                   tz = "America/Los_Angeles") {
  date_part <- sub(" .*$", "", as.character(df[[date_col]]))
  stamp <- paste(date_part, as.character(df[[time_col]]))
  df %>%
    mutate(
      datetime = suppressWarnings(parse_date_time(
        stamp, orders = c("mdY HMS", "mdY HM", "mdY IMS p", "mdY IM p"), tz = tz)),
      date     = as_date(datetime),
      hour     = hour(datetime),
      weekday  = wday(datetime, label = TRUE, week_start = 1),
      month    = month(datetime, label = TRUE),
      year     = year(datetime)
    )
}

#' Average number of records per hour slot on each weekday
#'
#' Raw counts are divided by how many times each weekday occurs between
#' `start` and `end`, so a weekday that appears more often is not over-counted.
#'
#' @param df A data frame with `hour` and `weekday` columns.
#' @param start,end Dates bounding the period (default: range of `df$date`).
#' @return A tibble with `weekday`, `hour`, `n` (total count), `days`
#'   (number of that weekday in the period), and `rate` (n / days).
#'   All 7 x 24 slots are included, with zeros where there were no records.
hour_weekday_rates <- function(df, start = min(df$date, na.rm = TRUE),
                               end = max(df$date, na.rm = TRUE)) {
  days <- tibble(date = seq(as_date(start), as_date(end), by = "day")) %>%
    mutate(weekday = wday(date, label = TRUE, week_start = 1)) %>%
    count(weekday, name = "days")
  grid <- expand.grid(weekday = levels(days$weekday), hour = 0:23,
                      stringsAsFactors = FALSE)
  df %>%
    filter(!is.na(hour), !is.na(weekday)) %>%
    mutate(weekday = as.character(weekday)) %>%
    count(weekday, hour, name = "n") %>%
    right_join(grid, by = c("weekday", "hour")) %>%
    mutate(n = coalesce(n, 0L),
           weekday = factor(weekday, levels = levels(days$weekday), ordered = TRUE)) %>%
    left_join(days, by = "weekday") %>%
    mutate(rate = n / days) %>%
    arrange(weekday, hour) %>%
    as_tibble()
}

#' UC Berkeley semester dates (first day of instruction to last day of finals)
#'
#' Source: UC Berkeley Office of the Registrar academic calendars.
#'
#' @return A tibble with `term`, `start`, and `end` (Date), in date order.
berkeley_semesters <- function() {
  tibble(
    term  = c("Spring 2024", "Fall 2024", "Spring 2025", "Fall 2025",
              "Spring 2026", "Fall 2026"),
    start = as_date(c("2024-01-16", "2024-08-28", "2025-01-21", "2025-08-27",
                      "2026-01-20", "2026-08-26")),
    end   = as_date(c("2024-05-10", "2024-12-20", "2025-05-16", "2025-12-19",
                      "2026-05-15", "2026-12-18"))
  )
}

#' Label dates as semester, summer break, or winter break
#'
#' @param dates Date vector.
#' @param semesters Tibble of semester windows from `berkeley_semesters()`.
#' @return Character vector: "Semester", "Summer break", "Winter break", or
#'   "Outside calendar" (before the first or after the last listed semester).
#'   Semester start and end dates count as "Semester".
label_academic_period <- function(dates, semesters = berkeley_semesters()) {
  dates <- as_date(dates)
  out <- rep("Outside calendar", length(dates))
  for (i in seq_len(nrow(semesters))) {
    out[dates >= semesters$start[i] & dates <= semesters$end[i]] <- "Semester"
    if (i < nrow(semesters)) {
      gap <- dates > semesters$end[i] & dates < semesters$start[i + 1]
      out[gap] <- if (startsWith(semesters$term[i], "Spring")) "Summer break" else "Winter break"
    }
  }
  out[is.na(dates)] <- NA_character_
  out
}

#' Shorten stop type labels
#'
#' @param x Character vector of stop types (`TypeOfStopDesc`), e.g. "Vehicular Stop".
#' @return Character vector: "Vehicle", "Pedestrian", "Bicycle", or NA for
#'   anything else.
short_stop_type <- function(x) {
  case_when(
    grepl("^Vehic", x, ignore.case = TRUE) ~ "Vehicle",
    grepl("^Pedes", x, ignore.case = TRUE) ~ "Pedestrian",
    grepl("^Bicyc", x, ignore.case = TRUE) ~ "Bicycle",
    TRUE                                   ~ NA_character_
  )
}

#' Chi-square test of independence with Cramer's V
#'
#' @param tab A contingency table or numeric matrix of counts
#'   (rows = groups, columns = categories), at least 2 x 2.
#' @return A one-row tibble: `chi2`, `df`, `p_value`, `cramers_v`
#'   (0 = no association, 1 = perfect), and `min_expected`
#'   (the test is unreliable if this is below 5).
chisq_cramers_v <- function(tab) {
  tab <- as.matrix(tab)
  test <- suppressWarnings(chisq.test(tab, correct = FALSE))
  k <- min(dim(tab)) - 1
  tibble(
    chi2         = unname(test$statistic),
    df           = unname(test$parameter),
    p_value      = test$p.value,
    cramers_v    = sqrt(unname(test$statistic) / (sum(tab) * k)),
    min_expected = min(test$expected)
  )
}
