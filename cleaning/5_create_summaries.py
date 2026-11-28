import pandas as pd

output_folder = "../dashboard_data"

rides = pd.read_csv(output_folder + "/ride_analysis.csv")
tickets = pd.read_csv(output_folder + "/ticket_analysis.csv")
raw_rides = pd.read_csv("../data/raw/rides.csv", parse_dates=["request_time", "pickup_time"])

monthly_city = rides.groupby(["request_month", "city"], as_index=False).agg(
    ride_requests=("ride_id", "count"),
    completed_rides=("is_completed", "sum"),
    cancelled_rides=("is_cancelled", "sum"),
    no_show_rides=("is_no_show", "sum"),
    paid_revenue=("fare_amount", "sum"),
    discounts=("realized_discount", "sum"),
    distance_km=("distance_km", "sum"),
    surge_sum=("surge_multiplier", "sum"),
)
monthly_city["full_fare_before_discount"] = monthly_city["paid_revenue"] + monthly_city["discounts"]
monthly_city["month_date"] = pd.to_datetime(monthly_city["request_month"] + "-01")

promo_feed = rides.groupby(["request_month", "city", "vehicle_type", "has_promo"], as_index=False).agg(
    ride_requests=("ride_id", "count"),
    completed_rides=("is_completed", "sum"),
    paid_revenue=("fare_amount", "sum"),
    realized_discount=("realized_discount", "sum"),
    distance_km=("distance_km", "sum"),
    cancelled_rides=("is_cancelled", "sum"),
    no_show_rides=("is_no_show", "sum"),
    failed_promo_discount=("failed_promo_discount", "sum"),
    surge_sum=("surge_multiplier", "sum"),
)
promo_feed["full_fare_before_discount"] = promo_feed["paid_revenue"] + promo_feed["realized_discount"]
promo_feed["month_date"] = pd.to_datetime(promo_feed["request_month"] + "-01")

zone_feed = rides.groupby(["request_month", "city", "pickup_zone"], as_index=False).agg(
    ride_requests=("ride_id", "count"),
    completed_rides=("is_completed", "sum"),
    cancelled_rides=("is_cancelled", "sum"),
    no_show_rides=("is_no_show", "sum"),
    wait_sum=("pickup_wait_minutes", "sum"),
)
zone_feed["month_date"] = pd.to_datetime(zone_feed["request_month"] + "-01")

support_detail = tickets.copy()
support_detail["ride_status"] = support_detail["ride_status"].fillna("no ride linked")
support_detail = support_detail.groupby(["ticket_month", "category", "severity", "resolved", "ride_status"], as_index=False).agg(
    tickets=("ticket_id", "count"),
    resolution_hours_sum=("resolution_time_hours", "sum"),
    resolved_tickets=("resolved", "sum"),
)
support_detail["month_date"] = pd.to_datetime(support_detail["ticket_month"] + "-01")

checks = []
checks.append("ride rows: " + str(len(rides)))
checks.append("ticket rows: " + str(len(tickets)))
checks.append("unique ride IDs: " + str(rides["ride_id"].is_unique))
checks.append("unique ticket IDs: " + str(tickets["ticket_id"].is_unique))
checks.append("missing user joins: " + str(rides["user_city"].isna().sum()))
checks.append("missing driver joins: " + str(rides["driver_city"].isna().sum()))
raw_wait = (raw_rides["pickup_time"] - raw_rides["request_time"]).dt.total_seconds() / 60
checks.append("negative raw pickup waits: " + str((raw_wait < 0).sum()))
checks.append("negative completed pickup waits: " + str((rides["pickup_wait_minutes"] < 0).sum()))
checks.append("completed rides with zero fare: " + str(((rides["is_completed"]) & (rides["fare_amount"] == 0)).sum()))
checks.append("status counts add to ride rows: " + str(rides["status"].value_counts().sum() == len(rides)))
checks.append("request date range: " + str(rides["request_time"].min()) + " to " + str(rides["request_time"].max()))
checks.append("paid revenue: " + str(round(rides["fare_amount"].sum(), 2)))
checks.append("full fare before discount: " + str(round(rides["full_fare_before_discount"].sum(), 2)))
checks.append("date-only tickets: " + str(tickets["ride_id"].isna().sum()))
user_churn_check = rides[["user_id", "user_churn_flag", "days_since_last_ride"]].drop_duplicates("user_id")
churn_contradictions = ((user_churn_check["user_churn_flag"] == False) & (user_churn_check["days_since_last_ride"] >= 60)).sum()
checks.append("churn flag contradictions: " + str(churn_contradictions))
full_users = pd.read_csv("../dashboard_data/cleaned/users_clean.csv", parse_dates=["last_ride_date"])
reference_date = pd.to_datetime(rides["request_time"]).max()
full_users["days_since_last_ride"] = (reference_date - full_users["last_ride_date"]).dt.days
full_churn_contradictions = ((full_users["churn_flag"] == False) & (full_users["days_since_last_ride"] >= 60)).sum()
checks.append("full users churn flag contradictions: " + str(full_churn_contradictions))
rate_total = (monthly_city["completed_rides"] + monthly_city["cancelled_rides"] + monthly_city["no_show_rides"]) / monthly_city["ride_requests"]
checks.append("city-month rates sum to 1: " + str(((rate_total.round(10)) == 1).all()))

monthly_city.to_csv(output_folder + "/monthly_city_summary.csv", index=False)
promo_feed.to_csv(output_folder + "/monthly_city_vehicle_promo.csv", index=False)
zone_feed.to_csv(output_folder + "/monthly_city_zone_summary.csv", index=False)
support_detail.to_csv(output_folder + "/monthly_support_detail.csv", index=False)

with open(output_folder + "/validation_report.txt", "w", encoding="utf-8") as file:
    file.write("\n".join(checks) + "\n")
print("Summary files and validation report created.")
print("\n".join(checks))
