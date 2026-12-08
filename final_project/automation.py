# Import libraries required for connecting to mysql
import mysql.connector

# Import libraries required for connecting to DB2 or PostgreSql
import psycopg2

# Connect to MySQL
mysql_conn = mysql.connector.connect(
    host="localhost",      # or "127.0.0.1" / "mysql" per your lab setup
    port=3306,
    user="root",           # replace if your lab uses a different MySQL user
    password="",           # replace if your lab sets a MySQL password
    database="sales"       # MySQL staging database
)
mysql_cursor = mysql_conn.cursor()

# Connect to DB2 or PostgreSql
pg_conn = psycopg2.connect(
    host="localhost",      # or "127.0.0.1" / your PostgreSQL host
    port="5432",
    user="postgres",      # replace if your lab uses a different Postgres user
    password="",          # replace if your lab sets a Postgres password
    dbname="postgres"     # replace if your lab uses a specific Postgres database
)
pg_cursor = pg_conn.cursor()


# Find out the last rowid from DB2 data warehouse or PostgreSql data warehouse
# The function get_last_rowid must return the last rowid of the table sales_data on the IBM DB2 database or PostgreSql.
def get_last_rowid():
    pg_cursor.execute("SELECT COALESCE(MAX(rowid), 0) FROM sales_data;")
    row = pg_cursor.fetchone()
    return row[0] if row else 0


last_row_id = get_last_rowid()
print("Last row id on production datawarehouse = ", last_row_id)


# List out all records in MySQL database with rowid greater than the one on the Data warehouse
# The function get_latest_records must return a list of all records that have a rowid greater than the last_row_id in the sales_data table in the sales database on the MySQL staging data warehouse.
def get_latest_records(rowid):
    query = """
        SELECT rowid, product_id, customer_id, quantity
        FROM sales_data
        WHERE rowid > %s
        ORDER BY rowid ASC;
    """
    mysql_cursor.execute(query, (rowid,))
    return mysql_cursor.fetchall()


new_records = get_latest_records(last_row_id)

print("New rows on staging datawarehouse = ", len(new_records))


# Insert the additional records from MySQL into DB2 or PostgreSql data warehouse.
# The function insert_records must insert all the records passed to it into the sales_data table in IBM DB2 database or PostgreSql.
def insert_records(records):
    if not records:
        return

    insert_query = """
        INSERT INTO sales_data (rowid, product_id, customer_id, quantity)
        VALUES (%s, %s, %s, %s);
    """
    pg_cursor.executemany(insert_query, records)
    pg_conn.commit()


insert_records(new_records)
print("New rows inserted into production datawarehouse = ", len(new_records))

# disconnect from mysql warehouse
mysql_cursor.close()
mysql_conn.close()

# disconnect from DB2 or PostgreSql data warehouse
pg_cursor.close()
pg_conn.close()

# End of program
