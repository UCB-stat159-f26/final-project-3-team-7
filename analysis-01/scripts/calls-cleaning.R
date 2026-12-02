library(dplyr)
library(tidyverse)
library(lubridate)
source("../src/helpers.R")

# loading raw data
raw = read.csv("../data/raw-calls-for-service.csv") %>%
      select(CreateDatetime, Call_Type)

# inspecting missing values
colSums(is.na(raw))

# convert timestamps to local time
clean = add_time_features(raw, "CreateDatetime")

# remove rows with missing timestamps
n_before = nrow(clean)
clean = clean %>% filter(!is.na(datetime))
n_dropped = n_before - nrow(clean)

cat("Rows before:", n_before, "\n")
cat("Rows dropped (missing/unparseable timestamp):", n_dropped, "\n")
cat("Rows after:", nrow(clean), "\n")

# group call types
clean %>%
count(Call_Type, sort=TRUE) %>%
head(15)

clean = clean %>%
mutate(call_group = collapse_call_types(Call_Type, top_n = 8))

clean %>%
count(call_group, sort=TRUE)

# saving data table
clean %>%
  mutate(datetime = format(datetime, "%Y-%m-%d %H:%M:%S")) %>%
  write_csv("../data/clean-calls-for-service.csv")