import os
import pandas as pd

clean_folder = "../dashboard_data/cleaned"
os.makedirs(clean_folder, exist_ok=True)

rides = pd.read_csv("../data/raw/rides.csv")
users = pd.read_csv("../data/raw/users.csv")
drivers = pd.read_csv("../data/raw/drivers.csv")
tickets = pd.read_csv("../data/raw/support_tickets.csv")

rides["request_time"] = pd.to_datetime(rides["request_time"], errors="coerce")
rides["pickup_time"] = pd.to_datetime(rides["pickup_time"], errors="coerce")
rides["dropoff_time"] = pd.to_datetime(rides["dropoff_time"], errors="coerce")
users["signup_date"] = pd.to_datetime(users["signup_date"], errors="coerce")
users["last_ride_date"] = pd.to_datetime(users["last_ride_date"], errors="coerce")
drivers["signup_date"] = pd.to_datetime(drivers["signup_date"], errors="coerce")
tickets["created_at"] = pd.to_datetime(tickets["created_at"], errors="coerce")

conversion_checks = []
conversion_checks.append("missing ride request times: " + str(rides["request_time"].isna().sum()))
conversion_checks.append("missing ride pickup times: " + str(rides["pickup_time"].isna().sum()))
conversion_checks.append("missing ride dropoff times: " + str(rides["dropoff_time"].isna().sum()))
conversion_checks.append("missing user signup dates: " + str(users["signup_date"].isna().sum()))
conversion_checks.append("missing user last ride dates: " + str(users["last_ride_date"].isna().sum()))
conversion_checks.append("missing driver signup dates: " + str(drivers["signup_date"].isna().sum()))
conversion_checks.append("missing ticket created times: " + str(tickets["created_at"].isna().sum()))

rides.to_csv(clean_folder + "/rides_clean.csv", index=False)
users.to_csv(clean_folder + "/users_clean.csv", index=False)
drivers.to_csv(clean_folder + "/drivers_clean.csv", index=False)
tickets.to_csv(clean_folder + "/tickets_clean.csv", index=False)

print("Cleaned files saved to", clean_folder)
print("rides:", rides.shape)
print("users:", users.shape)
print("drivers:", drivers.shape)
print("tickets:", tickets.shape)
print("Date conversion checks:")
print("\n".join(conversion_checks))

with open("../dashboard_data/cleaning_log.txt", "w", encoding="utf-8") as file:
    file.write("Dates converted using pandas.to_datetime.\n")
    file.write("Expected blanks include dropoff times for incomplete rides.\n")
    file.write("\n".join(conversion_checks) + "\n")
