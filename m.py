import pandas as pd
import utils

# ORIGINAL
df1 = pd.read_csv("data/original_paper.csv")
df1 = utils.preprocess_data(df1)
print("Original feature count:", df1.shape[1])

# GENERATED
df2 = pd.read_csv("data/your_generated.csv")
df2 = utils.preprocess_data(df2)
print("Generated feature count:", df2.shape[1])
