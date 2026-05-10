suppressWarnings(suppressMessages({
  args <- commandArgs(trailingOnly = TRUE)

  input_path <- if (length(args) >= 1) args[1] else ""
  output_dir <- if (length(args) >= 2) args[2] else file.path(getwd(), "analytics_output")

  if (!dir.exists(output_dir)) {
    dir.create(output_dir, recursive = TRUE)
  }

  if (nzchar(input_path) && file.exists(input_path)) {
    dataset <- read.csv(input_path, stringsAsFactors = FALSE)
  } else {
    dataset <- data.frame(
      title = c("Toyota Corolla", "Honda Civic", "Suzuki Alto", "Kia Sportage", "Hyundai Tucson"),
      price = c(2800000, 3200000, 1800000, 8200000, 7500000),
      city = c("Islamabad", "Lahore", "Karachi", "Lahore", "Islamabad"),
      budget = c(3000000, 3500000, 2000000, 8500000, 7800000),
      stringsAsFactors = FALSE
    )
  }

  if (!"price" %in% names(dataset)) {
    dataset$price <- c(2800000, 3200000, 1800000, 8200000, 7500000)[seq_len(nrow(dataset))]
  }

  if (!"city" %in% names(dataset)) {
    dataset$city <- rep(c("Islamabad", "Lahore", "Karachi"), length.out = nrow(dataset))
  }

  if (!"budget" %in% names(dataset)) {
    dataset$budget <- dataset$price
  }

  png(file.path(output_dir, "price_distribution.png"), width = 900, height = 600)
  hist(dataset$price, breaks = 10, col = "steelblue", main = "Price Distribution", xlab = "Price (PKR)")
  dev.off()

  city_counts <- sort(table(dataset$city), decreasing = TRUE)
  png(file.path(output_dir, "city_availability.png"), width = 900, height = 600)
  barplot(city_counts, col = "darkseagreen3", main = "City-wise Availability", ylab = "Cars")
  dev.off()

  budget_bins <- cut(dataset$budget, breaks = c(0, 2000000, 4000000, 6000000, 8000000, Inf), include.lowest = TRUE)
  budget_counts <- table(budget_bins)
  png(file.path(output_dir, "budget_vs_cars.png"), width = 900, height = 600)
  barplot(budget_counts, col = "goldenrod", main = "Budget vs Number of Cars", ylab = "Cars")
  dev.off()
}))
