import pandas as pd
from scipy.io import arff

data = arff.loadarff('Training Dataset.arff')
df = pd.DataFrame(data[0])

# Convert byte values to normal integers
for col in df.columns:
    df[col] = df[col].apply(lambda x: int(x.decode('utf-8')))

df.to_csv('phishing.csv', index=False)

print("CLEAN CSV CREATED")