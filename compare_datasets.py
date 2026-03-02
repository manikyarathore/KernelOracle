import pandas as pd
import utils1

# Load original dataset
df_original = pd.read_csv("data/original_paper.csv")
df_original = utils1.preprocess_original(df_original)

# Load generated dataset
df_generated = pd.read_csv("data/your_generated.csv")
df_generated = utils1.preprocess_generated(df_generated)

print("===== ORIGINAL DATASET =====")
print("Count:", len(df_original))
print("Mean time_delta_ms:", df_original["time_delta_ms"].mean())
print("Std time_delta_ms:", df_original["time_delta_ms"].std())
print("Min:", df_original["time_delta_ms"].min())
print("Max:", df_original["time_delta_ms"].max())

print("\n===== GENERATED DATASET =====")
print("Count:", len(df_generated))
print("Mean time_delta_ms:", df_generated["time_delta_ms"].mean())
print("Std time_delta_ms:", df_generated["time_delta_ms"].std())
print("Min:", df_generated["time_delta_ms"].min())
print("Max:", df_generated["time_delta_ms"].max())