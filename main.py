import pandas as pd

df = pd.read_csv('train_transaction.csv')
print(df.shape)           # Should show (590540, 394)
print(df['isFraud'].value_counts())  # Shows fraud vs legit count
print(df.head())          # Preview first 5 rows

