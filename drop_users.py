import pymysql
c = pymysql.connect(host="127.0.0.1", port=3306, user="root", password="", autocommit=True)
q = c.cursor()
q.execute("DROP TABLE IF EXISTS reflex_inventory.users")
q.execute("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='reflex_inventory' AND table_name='users'")
print("users tables left in reflex_inventory:", q.fetchone()[0])
