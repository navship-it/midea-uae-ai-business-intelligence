
import pyodbc

server = "localhost"
database = "Midea_UAE_BI"
driver = "ODBC Driver 18 for SQL Server"

connection_string = (
    f"DRIVER={{{driver}}};"
    f"SERVER={server};"
    f"DATABASE={database};"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

try:
    connection = pyodbc.connect(connection_string)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            DB_NAME() AS DatabaseName,
            @@SERVERNAME AS ServerName
    """)

    result = cursor.fetchone()

    print("SUCCESS: Python connected to SQL Server!")
    print("Database:", result.DatabaseName)
    print("Server:", result.ServerName)

    cursor.close()
    connection.close()

except Exception as error:
    print("CONNECTION FAILED")
    print(error)
