import os
import pandas as pd

feature_folder = "../dashboard_data/features"
os.makedirs(feature_folder, exist_ok=True)

rides = pd.read_csv("../dashboard_data/cleaned/rides_clean.csv", parse_dates=["request_time", "pickup_time", "dropoff_time"])
tickets = pd.read_csv("../dashboard_data/cleaned/tickets_clean.csv", parse_dates=["created_at"])

rides["request_date"] = rides["request_time"].dt.date
rides["request_month"] = rides["request_time"].dt.to_period("M").astype(str)
rides["request_day"] = rides["request_time"].dt.day_name()
rides["request_hour"] = rides["request_time"].dt.hour
rides["is_completed"] = rides["status"] == "completed"
rides["is_cancelled"] = rides["status"].isin(["cancelled_driver", "cancelled_user"])
rides["is_no_show"] = rides["status"] == "no_show"
rides["is_failed_request"] = rides["status"] != "completed"
rides["has_promo"] = rides["promo_code_used"].fillna(False)
rides["pickup_wait_minutes"] = ((rides["pickup_time"] - rides["request_time"]).dt.total_seconds() / 60).where(rides["is_completed"])
rides["trip_duration_minutes"] = (rides["dropoff_time"] - rides["pickup_time"]).dt.total_seconds() / 60

rides["realized_discount"] = rides["promo_discount"].where(rides["is_completed"], 0).fillna(0)
rides["failed_promo_discount"] = rides["promo_discount"].where(~rides["is_completed"], 0).fillna(0)
rides["full_fare_before_discount"] = rides["fare_amount"] + rides["realized_discount"]
rides["fare_per_km"] = rides["fare_amount"].where(rides["is_completed"]) / rides["distance_km"]

rides.to_csv(feature_folder +"/rides_features.csv", index=False)

tickets["ticket_date"] = tickets["created_at"].dt.date
tickets["ticket_month"] = tickets["created_at"].dt.to_period("M").astype(str)
tickets["ticket_hour"] = tickets["created_at"].dt.hour.where(tickets["ride_id"].notna())
tickets["is_unresolved"] = tickets["resolved"] == False
tickets["has_ride_reference"] = tickets["ride_id"].notna()
tickets["has_driver_reference"] = tickets["driver_id"].notna()
tickets.to_csv(feature_folder +"/tickets_features.csv", index=False)

print("Feature files saved to", feature_folder)
