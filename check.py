import pymysql
c = pymysql.connect(host="127.0.0.1", port=3306, user="root", password="")
q = c.cursor()
q.execute("SELECT @@datadir, @@version, @@port")
print("SERVER:", q.fetchall())
q.execute("SHOW DATABASES")
print("DATABASES:", [r[0] for r in q.fetchall()])
q.execute("SELECT table_schema, table_type FROM information_schema.tables WHERE table_name='users'")
print("USERS FOUND IN:", q.fetchall())
try:
    q.execute("SHOW CREATE TABLE reflex_inventory.users")
    print(q.fetchall()[0][1])
except Exception as e:
    print("reflex_inventory.users:", e)
