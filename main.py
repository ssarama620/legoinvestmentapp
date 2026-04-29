from data.brickset_client import fetch_sets
from scoring.scoring_model import calculate_investment_score, recommendation

df = fetch_sets()

df["investment_score"] = df.apply(calculate_investment_score, axis=1)
df["recommendation"] = df["investment_score"].apply(recommendation)

print(df[["set_number", "name", "theme", "release_year", "retail_price", "pieces", "minifigs", "wanted_by", "retiring_flag", "investment_score", "recommendation"]])

df.to_csv("data/scored_sets.csv", index=False)
print("\nSaved scored_sets.csv")

top_buys = df[df["recommendation"] == "Buy"].sort_values(by="investment_score", ascending=False)
print("\nTop Sets to Buy:")
print(top_buys[["set_number", "name", "theme", "retail_price", "minifigs", "wanted_by", "investment_score"]])

print(f"\nAverage Retail Price: ${df['retail_price'].mean():.2f}")
print(f"Price Range: ${df['retail_price'].min():.2f} - ${df['retail_price'].max():.2f}")
