import pandas as pd

folder = "../dashboard_data/"
files = ["monthly_city_summary", "monthly_city_vehicle_promo", "monthly_city_zone_summary",
         "monthly_support_detail", "monthly_support_summary", "monthly_hour_weekday_summary", "driver_summary", "user_ride_summary"]

for name in files:
    df = pd.read_csv(folder + name + ".csv")
    print(name, df.shape)
    print(df.dtypes.to_string())
    print(df.head(2).to_string())
    print()