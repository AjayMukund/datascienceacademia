import shutil, os
for f in ("sales_report.xlsx", "quarterly.xlsx", "sales.csv"):
    shutil.copy(os.path.join(r"E:\Projects\Data_Science_Academia\assets\data\excel", f), f)
