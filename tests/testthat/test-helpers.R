library(testthat)
library(dplyr)
library(here)
source(here("src","helpers.R"))

test_that("add_time_features converts UTC to Pacific time", {
  df <- data.frame(CreateDatetime = c("2026/09/24 20:45:49+00",   # PDT, UTC-7
                                      "2026/01/15 08:00:00+00"))  # PST, UTC-8
  out <- add_time_features(df)
  expect_equal(out$hour, c(13, 0))
})

test_that("add_time_features gives NA for missing timestamps", {
  df <- data.frame(CreateDatetime = c("2026/09/24 20:45:49+00", NA))
  out <- add_time_features(df)
  expect_true(is.na(out$hour[2]))
})

test_that("collapse_call_types keeps top categories and lumps the rest", {
  x <- c("a", "a", "a", "b", "b", "c")
  expect_equal(collapse_call_types(x, top_n = 2),
               c("a", "a", "a", "b", "b", "Other"))
})

test_that("count_by returns correct counts", {
  df <- data.frame(g = c("a", "a", "b"))
  out <- count_by(df, g)
  expect_equal(out$n[out$g == "a"], 2)
})

test_that("plot_hour_heatmap returns a ggplot", {
  df <- data.frame(hour = 0:1, weekday = factor("Mon"), n = c(5, 10))
  expect_s3_class(plot_hour_heatmap(df), "ggplot")
})

test_that("group_incident_types groups known types and defaults to Other", {
  x <- c("Burglary Auto", "Theft from Auto", "Robbery", "Vandalism",
         "Identity Theft", "2nd Response")
  expect_equal(group_incident_types(x),
               c("Burglary", "Theft", "Violent", "Disturbance/Vandalism",
                 "Fraud", "Other"))
})