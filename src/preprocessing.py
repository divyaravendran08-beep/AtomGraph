
import pandas as pd

print("AtmoGraph - Dataset Loading Started")

df = pd.read_csv(
    "Data/Raw/DataCoSupplyChainDataset.csv",
    encoding="latin1"
)

print("\nDataset Shape:", df.shape)

print("\nFirst 5 Records:")
print(df.head())

print("\nColumn Names:")
print(df.columns.tolist())

print("\nMissing Values:")
print(df.isnull().sum())

print("\nDataset Information:")
df.info()

print("\nDataset Loaded Successfully!")
