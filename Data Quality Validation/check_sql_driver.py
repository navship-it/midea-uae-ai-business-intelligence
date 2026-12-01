
import pyodbc

print("Available SQL Server ODBC drivers:")
for driver in pyodbc.drivers():
    if "SQL Server" in driver:
        print(driver)
