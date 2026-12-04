library(testthat)
library(dplyr)
source("../../src/stops-helpers.R")

test_that("add_stop_time_features parses local date and time formats", {
  df <- data.frame(StopDate = c("01/22/2024", "06/15/2024 12:00:00 AM", "bad"),
                   StopTime = c("08:15", "23:59:00", "10:00"))
  out <- add_stop_time_features(df)
  expect_equal(out$hour, c(8, 23, NA))
  expect_equal(as.character(out$weekday[1]), "Mon")
  expect_equal(out$date[2], as.Date("2024-06-15"))
})

test_that("hour_weekday_rates divides counts by number of each weekday", {
  # Two Mondays in range, one stop each Monday at 9am -> rate 1
  df <- add_stop_time_features(data.frame(
    StopDate = c("01/01/2024", "01/08/2024"), StopTime = c("09:00", "09:30")))
  out <- hour_weekday_rates(df, start = "2024-01-01", end = "2024-01-14")
  expect_equal(nrow(out), 7 * 24)
  expect_equal(out$rate[out$weekday == "Mon" & out$hour == 9], 1)
  expect_equal(out$rate[out$weekday == "Tue" & out$hour == 9], 0)
})

test_that("label_academic_period labels semesters and breaks", {
  dates <- as.Date(c("2024-01-01", "2024-02-01", "2024-07-04",
                     "2024-12-25", "2027-03-01"))
  expect_equal(label_academic_period(dates),
               c("Outside calendar", "Semester", "Summer break",
                 "Winter break", "Outside calendar"))
})

test_that("label_academic_period counts the last day of finals as Semester", {
  expect_equal(label_academic_period(as.Date(c("2024-05-10", "2024-05-11"))),
               c("Semester", "Summer break"))
})

test_that("short_stop_type maps known types and gives NA otherwise", {
  expect_equal(short_stop_type(c("Vehicular Stop", "Pedestrian Stop",
                                 "Bicycle Stop", "Unknown")),
               c("Vehicle", "Pedestrian", "Bicycle", NA))
})

test_that("chisq_cramers_v detects no association and strong association", {
  same <- chisq_cramers_v(matrix(c(50, 50, 50, 50), 2))
  expect_equal(same$p_value, 1)
  expect_equal(same$cramers_v, 0)

  strong <- chisq_cramers_v(matrix(c(90, 10, 10, 90), 2))
  expect_lt(strong$p_value, 0.001)
  expect_gt(strong$cramers_v, 0.5)
})
