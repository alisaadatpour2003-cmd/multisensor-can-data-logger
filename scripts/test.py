import pandas as pd

df1=pd.read_csv("IMU4_6.csv")
df2=pd.read_csv("IMU4_7.csv")

res=pd.merge_asof(df1, df2, on="TimeStamp", direction="nearest")