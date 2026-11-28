# %%
import pandas as pd

rides = pd.read_csv("../data/raw/rides.csv")
users = pd.read_csv("../data/raw/users.csv")
drivers = pd.read_csv("../data/raw/drivers.csv")
tickets = pd.read_csv("../data/raw/support_tickets.csv")
# %%
print(rides.shape, users.shape, drivers.shape, tickets.shape)
print(rides.info())
print(users.info())
print(drivers.info())
print(tickets.info())
# row counts match the brief.. dates came in as text so fixing that
for c in ["request_time", "pickup_time", "dropoff_time"]:
    rides[c] = pd.to_datetime(rides[c])
for c in ["signup_date", "last_ride_date"]:
    users[c] = pd.to_datetime(users[c])
drivers["signup_date"] = pd.to_datetime(drivers["signup_date"])
tickets["created_at"] = pd.to_datetime(tickets["created_at"])

# %%
print(rides.isna().sum()[rides.isna().sum() > 0])
# dropoff and both ratings are blank on 22362 rows, same number so probably the same rides
print(pd.crosstab(rides.status, rides.dropoff_time.isna()))
# yes, only non completed rides. blanks are expected

# %%
print(rides.ride_id.duplicated().sum(), rides.duplicated().sum())
# no duplicates
# %%
print(rides.status.value_counts())
print(rides.city.value_counts())
# no typos in status or city, 12 cities with about 10k rides each

# %%
print(rides.request_time.min(), rides.request_time.max())
print(rides.groupby(rides.request_time.dt.to_period("M")).size())
# brief says 4 months but data is 12 months. Jul 2023 to Jun 2024 and about 10k a month

# %%
print(rides[["fare_amount", "surge_multiplier", "distance_km", "rating_by_user"]].describe())
# surge min is 1, ratings 1 to 5

# %%
print((rides.pickup_time < rides.request_time).sum())
print(((rides.status != "completed") & (rides.fare_amount > 0)).sum())
# no pickup before request. also no fares was given on cancelled rides

# %%
promo = rides[rides.promo_code_used]
print(len(promo), rides.promo_code_used.mean())
print((promo.status == "completed").mean(), (rides[~rides.promo_code_used].status == "completed").mean())
# only 15.6% of rides use a promo
# completion is 81.4% with or without a promo.. so promos do not change it

# %%
print(drivers[["avg_rating", "acceptance_rate", "cancellation_rate"]].describe())
# drivers are fine overall

# %%
print(rides.user_id.isin(users.user_id).mean(), rides.driver_id.isin(drivers.driver_id).mean())
print(tickets.ride_id.dropna().isin(rides.ride_id).mean())
# every key matches, no orphans

# %%
blank = tickets[tickets.ride_id.isna()]
print(len(blank), (blank.created_at.dt.hour == 0).sum())
# all 3981 tickets with no ride_id are at exactly midnight

# %%
last = rides.request_time.max()
users["days_since"] = (last - users.last_ride_date).dt.days
print(users.churn_flag.mean())
print(((~users.churn_flag) & (users.days_since >= 60)).sum())
# 79.6% flagged churned. 1156 users are not flagged but have been inactive 60+ days
# flag and dates disagree, keep both and note it

# %%
rides_per_user = rides.groupby("user_id").size()
check = users.set_index("user_id").total_rides.corr(rides_per_user)
print(check)
# users.total_rides has no link to ride counts in rides.csv (about 0.005)
# %%
