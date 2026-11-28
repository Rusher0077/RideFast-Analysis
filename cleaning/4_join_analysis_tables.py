import pandas as pd

clean_folder = "../dashboard_data/cleaned"
feature_folder = "../dashboard_data/features"
output_folder = "../dashboard_data"

rides = pd.read_csv(feature_folder + "/rides_features.csv")
users = pd.read_csv(clean_folder + "/users_clean.csv")
drivers = pd.read_csv(clean_folder + "/drivers_clean.csv")
tickets = pd.read_csv(feature_folder + "/tickets_features.csv")

user_columns = users[["user_id", "signup_date", "last_ride_date", "city", "total_rides", "promo_rides", "wallet_balance", "churn_flag"]]
user_columns = user_columns.rename(columns={
    "signup_date": "user_signup_date",
    "last_ride_date": "user_last_ride_date",
    "city": "user_city",
    "total_rides": "user_lifetime_rides",
    "promo_rides": "user_promo_rides",
    "wallet_balance": "user_wallet_balance",
    "churn_flag": "user_churn_flag",
})

driver_columns = drivers[["driver_id", "city", "vehicle_type", "status", "avg_rating", "acceptance_rate", "cancellation_rate", "online_hours_monthly"]]
driver_columns = driver_columns.rename(columns={
    "city": "driver_city",
    "vehicle_type": "driver_vehicle_type",
    "status": "driver_status",
    "avg_rating": "driver_avg_rating",
    "acceptance_rate": "driver_acceptance_rate",
    "cancellation_rate": "driver_cancellation_rate",
    "online_hours_monthly": "driver_online_hours_monthly",
})

ride_analysis = rides.merge(user_columns, on="user_id", how="left", validate="many_to_one")
ride_analysis = ride_analysis.merge(driver_columns, on="driver_id", how="left", validate="many_to_one")
latest_request_date = pd.to_datetime(ride_analysis["request_time"]).max()
ride_analysis["days_since_last_ride"] = (latest_request_date - pd.to_datetime(ride_analysis["user_last_ride_date"])).dt.days
ride_analysis["churn_by_last_ride_date"] = ride_analysis["days_since_last_ride"] >= 60
ride_analysis["city_matches_user"] = ride_analysis["city"] == ride_analysis["user_city"]
ride_analysis["city_matches_driver"] = ride_analysis["city"] == ride_analysis["driver_city"]
ride_analysis.to_csv(output_folder + "/ride_analysis.csv", index=False)

ride_lookup = rides[["ride_id", "city", "status", "vehicle_type", "fare_amount"]]
ride_lookup = ride_lookup.rename(columns={"city": "ride_city", "status": "ride_status", "vehicle_type": "ride_vehicle_type", "fare_amount": "ride_fare_amount"})
user_lookup = users[["user_id", "city", "churn_flag"]].rename(columns={"city": "user_city", "churn_flag": "user_churn_flag"})
driver_lookup = drivers[["driver_id", "city", "status"]].rename(columns={"city": "driver_city", "status": "driver_status"})

ticket_analysis = tickets.merge(ride_lookup, on="ride_id", how="left", validate="many_to_one")
ticket_analysis = ticket_analysis.merge(user_lookup, on="user_id", how="left", validate="many_to_one")
ticket_analysis = ticket_analysis.merge(driver_lookup, on="driver_id", how="left", validate="many_to_one")
ticket_analysis.to_csv(output_folder + "/ticket_analysis.csv", index=False)

print("Created ride_analysis.csv:", ride_analysis.shape)
print("Created ticket_analysis.csv:", ticket_analysis.shape)
