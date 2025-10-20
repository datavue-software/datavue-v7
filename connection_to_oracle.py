import oracledb
import pandas as pd

def get_connection():
    try:
        conn = oracledb.connect(
            user="admin",
            password="************",
            dsn="************database_low",
            config_dir=r"C:\Users\abc\oracle_wallet",
            wallet_location=r"C:\Users\abc\oracle_wallet",
            wallet_password="************"
        )
        print("Connected to Oracle DB")
        return conn
    except oracledb.Error as e:
        print("Connection failed:")
        print(e)
        return None


# def create_table_if_not_exists(conn):
#     cursor = conn.cursor()
#     try:
#         cursor.execute("""
#         BEGIN
#             EXECUTE IMMEDIATE '
#             CREATE TABLE dummy_raw_maize_sales (
#                 date DATE,
#                 customer_name VARCHAR2(255),
#                 customer_category VARCHAR2(255),
#                 customer_company_size VARCHAR2(255),
#                 satisfaction_rating NUMBER,
#                 discount_offered VARCHAR2(255),
#                 discount_amount_percent NUMBER,
#                 product_name VARCHAR2(255),
#                 base_price_per_ton NUMBER,
#                 warehouse_name VARCHAR2(255),
#                 warehouse_region VARCHAR2(255),
#                 tons_sold_seasonal_amount FLOAT,
#                 final_tons_sold FLOAT,
#                 sale_amount FLOAT
#             )';
#         EXCEPTION
#             WHEN OTHERS THEN
#                 IF SQLCODE != -955 THEN -- -955 = ORA-00955: name is already used
#                     RAISE;
#                 END IF;
#         END;
#         """)
#         print("Table checked/created.")
#     finally:
#         cursor.close()

def create_table_if_not_exists(conn):
    cursor = conn.cursor()
    try:
        cursor.execute("""
        CREATE TABLE sales_data (
            sale_date DATE,
            customer_name VARCHAR2(255),
            customer_category VARCHAR2(255),
            customer_company_size VARCHAR2(255),
            satisfaction_rating NUMBER,
            discount_offered VARCHAR2(255),
            discount_amount_percent NUMBER,
            product_name VARCHAR2(255),
            base_price_per_ton NUMBER,
            warehouse_name VARCHAR2(255),
            warehouse_region VARCHAR2(255),
            tons_sold_seasonal_amount NUMBER,
            final_tons_sold NUMBER,
            sale_amount NUMBER
        )
        """)
        print("Table created.")
    except oracledb.DatabaseError as e:
        error_obj, = e.args
        if error_obj.code == 955:
            print("Table already exists.")
        else:
            raise
    finally:
        cursor.close()



# def create_table_if_not_exists(conn):
#     cursor = conn.cursor()
#     try:
#         cursor.execute("""
#     CREATE TABLE employees_2 (
#         employee_id NUMBER PRIMARY KEY,
#         employee_name VARCHAR2(100),
#         department_id NUMBER
#     )
#     """)
    
#     except Exception as e:
#         print("Error", e)


def insert_dataframe(df, conn):
    # Remove unwanted columns
    # columns_to_remove = """
    # days_from_start years_from_start growth_factor days_from_start_10
    # point_of_leave do_not_deactivate month year seasonal_factor
    # discount_price_per_ton tons_sold
    # """.split()
    # df = df.drop(columns=columns_to_remove, errors='ignore')

    # Prepare data as list of tuples
    data = [tuple(row) for row in df.itertuples(index=False, name=None)]

    insert_sql = """
    INSERT INTO sales_data (
        sale_date, customer_name, customer_category, customer_company_size,
        satisfaction_rating, discount_offered, discount_amount_percent,
        product_name, base_price_per_ton, warehouse_name, warehouse_region,
        tons_sold_seasonal_amount, final_tons_sold, sale_amount
    ) VALUES (
        :1, :2, :3, :4, :5, :6, :7, :8, :9, :10, :11, :12, :13, :14
    )
    """

    cursor = conn.cursor()
    try:
        cursor.executemany(insert_sql, data)
        conn.commit()
        print("Data inserted successfully.")
    finally:
        cursor.close()


df = pd.read_csv("partial_csv.csv", parse_dates=["sale_date"])

conn = get_connection()

if conn:
    create_table_if_not_exists(conn)
    insert_dataframe(df, conn)
    conn.close()