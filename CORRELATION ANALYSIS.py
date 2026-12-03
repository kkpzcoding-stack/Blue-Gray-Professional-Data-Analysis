from pathlib import Path
import pandas as pd

file_path = (
    Path(__file__).resolve().parent
    / "Solar Panel Data Set.xlsx"
)

# หัวตารางอยู่แถวที่ 7 จึงใช้ header=6
df = pd.read_excel(file_path, sheet_name="Sheet1", header=6)

# เลือกเฉพาะแถวที่มีเดือนและวันที่
df = df.dropna(subset=["Month", "Date"]).copy()

df["date"] = pd.to_datetime({
    "year": 2022,
    "month": df["Month"],
    "day": df["Date"],
})

columns = [
    "date", "Inv-1", "Inv-2", "Main",
    "Ghi", "AirTemp",
    "PM2.5 (ug/m3)", "PM10 (ug/m3)",
]

print(df[columns].head())
print("จำนวนวัน:", len(df))

import matplotlib.pyplot as plt

# 1. ทำให้คอลัมน์ที่ใช้เป็นตัวเลข
numeric_columns = ["Inv-1", "Inv-2", "Main", "PM2.5 (ug/m3)", "Ghi"]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# 2. ทำเครื่องหมายข้อมูลที่ต้องระวัง
missing_output = df[["Inv-1", "Inv-2", "Main"]].isna().any(axis=1)

zero_both = (df["Inv-1"] == 0) & (df["Inv-2"] == 0)

sum_mismatch = (
    ~missing_output
    & ((df["Inv-1"] + df["Inv-2"] - df["Main"]).abs() > 0.01)
)

missing_inputs = df[["PM2.5 (ug/m3)", "Ghi"]].isna().any(axis=1)

# สำหรับกราฟเบื้องต้น:
# แยกวันที่ผลผลิตหาย เป็นศูนย์ทั้งคู่ หรือยอดรวมไม่ตรง ออกก่อน
exclude = missing_output | zero_both | sum_mismatch | missing_inputs

plot_data = df.loc[~exclude].copy()

print("\nจำนวนวันทั้งหมด:", len(df))
print("วันที่แยกออกจากกราฟ:", int(exclude.sum()))
print("วันที่ใช้พล็อต:", len(plot_data))

print("\nรายการวันที่แยกออก:")
print(
    df.loc[exclude, ["date", "Inv-1", "Inv-2", "Main"]]
    .to_string(index=False)
)

# 3. วาดกราฟสองรูป โดยใช้สเกลแกน Y ร่วมกัน
fig, axes = plt.subplots(
    1, 2,
    figsize=(12, 5),
    sharey=True,
)

axes[0].scatter(
    plot_data["PM2.5 (ug/m3)"],
    plot_data["Main"],
    s=24,
    alpha=0.6,
)
axes[0].set_xlabel("PM2.5 (µg/m³)")
axes[0].set_ylabel("Daily output — Main (unit unconfirmed)")
axes[0].set_title("PM2.5 vs solar output")

axes[1].scatter(
    plot_data["Ghi"],
    plot_data["Main"],
    s=24,
    alpha=0.6,
    color="darkorange",
)
axes[1].set_xlabel("GHI (as recorded; unit unconfirmed)")
axes[1].set_title("GHI vs solar output")

for ax in axes:
    ax.grid(alpha=0.2)
    ax.set_axisbelow(True)

fig.suptitle(
    f"Jaipur solar plant, 2022 | {len(plot_data)} days"
)
plt.tight_layout()
plt.show()

