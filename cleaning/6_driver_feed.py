import pandas as pd

rides = pd.read_csv("../dashboard_data/ride_analysis.csv")
drivers = pd.read_csv("../dashboard_data/cleaned/drivers_clean.csv")

rides["driver_cancelled"] = rides["status"] == "cancelled_driver"
rides["user_cancelled"] = rides["status"] == "cancelled_user"

by_driver = rides.groupby("driver_id", as_index=False).agg(
    ride_requests=("ride_id", "count"),
    completed_rides=("is_completed", "sum"),
    driver_cancelled_rides=("driver_cancelled", "sum"),
    user_cancelled_rides=("user_cancelled", "sum"),
    no_show_rides=("is_no_show", "sum"),
    paid_revenue=("fare_amount", "sum"),
    wait_sum=("pickup_wait_minutes", "sum"),
)

cols = drivers[["driver_id", "status", "cancellation_rate", "acceptance_rate", "avg_rating", "online_hours_monthly", "total_rides"]]
cols = cols.rename(columns={
    "status": "driver_status",
    "cancellation_rate": "recorded_cancellation_rate",
    "acceptance_rate": "recorded_acceptance_rate",
    "total_rides": "lifetime_rides",
})

feed = by_driver.merge(cols, on="driver_id", how="left", validate="one_to_one")
feed["driver_group"] = "Other drivers"
feed.loc[feed["recorded_cancellation_rate"] > 0.3, "driver_group"] = "High cancel (above 0.3)"
feed["cancel_band"] = pd.cut(feed["recorded_cancellation_rate"], [0, 0.05, 0.1, 0.15, 0.2, 0.3, 1], labels=["0 to 0.05", "0.05 to 0.1", "0.1 to 0.15", "0.15 to 0.2", "0.2 to 0.3", "above 0.3"]).astype(str)

feed.to_csv("../dashboard_data/driver_summary.csv", index=False)
