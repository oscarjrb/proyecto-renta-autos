import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="BaseDatosEduardo20.",
    database="rentaCar",
)

cursor = conn.cursor()
cursor.execute("SELECT COUNT(*) FROM Clientes;")
print("Total clientes:", cursor.fetchone()[0])

cursor.close()
conn.close()