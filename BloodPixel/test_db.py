import mysql.connector

try:
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Awais@111",
        database="bloodpixel_db"
    )

    print("BloodPixel Database Connected Successfully!")

    db.close()

except mysql.connector.Error as error:
    print("Connection Failed:", error)