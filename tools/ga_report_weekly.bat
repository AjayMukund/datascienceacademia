@echo off
rem Weekly website report: run by the Windows scheduled task "DSA weekly website report" (Mondays 09:00).
cd /d E:\Projects\Data_Science_Academia
if not exist exports\analytics mkdir exports\analytics
E:\dsa-scratch\gavenv\Scripts\python.exe tools\ga_report.py --open > exports\analytics\last-run.log 2>&1
