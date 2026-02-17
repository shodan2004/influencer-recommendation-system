import pandas as pd

# load dataset
df = pd.read_csv("data/Instagram.csv")

# basic cleaning
df = df.dropna(subset=["post_user"])
df["likes_number"] = pd.to_numeric(df["likes_number"], errors="coerce").fillna(0)
df["replies_number"] = pd.to_numeric(df["replies_number"], errors="coerce").fillna(0)

# group by influencer (post_user)
inf_df = df.groupby("post_user").agg({
    "likes_number": "mean",
    "replies_number": "mean",
    "comment_id": "count"
}).reset_index()

# rename columns
inf_df = inf_df.rename(columns={
    "post_user": "name",
    "comment_id": "total_comments"
})

# create engagement score
inf_df["engagement_rate"] = (
    inf_df["likes_number"] * 0.7 +
    inf_df["replies_number"] * 0.3
)

# fake followers estimation (for demo purpose)
inf_df["followers"] = inf_df["total_comments"] * 100

# category placeholder
inf_df["category"] = "general"

# budget based on followers
def budget_level(f):
    if f < 50000:
        return "low"
    elif f < 200000:
        return "medium"
    return "high"

inf_df["budget"] = inf_df["followers"].apply(budget_level)

# audience placeholder
inf_df["audience_age"] = "18-25"

# final dataset
final_df = inf_df[[
    "name",
    "category",
    "followers",
    "engagement_rate",
    "budget",
    "audience_age"
]]

# save cleaned file
final_df.to_csv("data/influencers_clean.csv", index=False)

print("✅ influencers_clean.csv created")
print(final_df.head())
