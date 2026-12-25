import os
import mysql.connector

local = mysql.connector.connect(
    host="localhost",
    user="root",
    password=os.environ["LOCAL_DB_PASSWORD"],
    database="bloodpixel_db"
)

cloud = mysql.connector.connect(
    host=os.environ["DB_HOST"],
    port=int(os.environ["DB_PORT"]),
    user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    database=os.environ["DB_NAME"],
    ssl_ca=os.environ["DB_SSL_CA"],
    ssl_verify_cert=True,
    ssl_verify_identity=True
)

tables = [
    "donors",
    "blood_requests",
    "donor_contact_requests"
]

try:
    source = local.cursor(dictionary=True)
    target = cloud.cursor()

    for table in tables:
        source.execute(f"SELECT * FROM `{table}`")
        rows = source.fetchall()

        source.execute(f"SHOW CREATE TABLE `{table}`")
        create_sql = source.fetchone()["Create Table"]

        target.execute(create_sql)

        if rows:
            columns = list(rows[0].keys())
            column_sql = ", ".join(f"`{c}`" for c in columns)
            placeholders = ", ".join(["%s"] * len(columns))

            insert_sql = (
                f"INSERT INTO `{table}` ({column_sql}) "
                f"VALUES ({placeholders})"
            )

            values = [
                tuple(row[c] for c in columns)
                for row in rows
            ]

            target.executemany(insert_sql, values)

        cloud.commit()
        print(f"SUCCESS: {table} - {len(rows)} records transferred")

    print("\nBloodPixel migration completed!")

except Exception as error:
    cloud.rollback()
    print("Migration failed:", error)

finally:
    source.close()
    target.close()
    local.close()
    cloud.close()