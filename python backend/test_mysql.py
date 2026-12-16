import mysql.connector

passwords = ['', 'root', 'admin', 'password', '1234', '123456', '12345678', 'root123', 'admin123', 'mysql']
found = False

for p in passwords:
    try:
        conn = mysql.connector.connect(host='127.0.0.1', user='root', password=p)
        if conn.is_connected():
            print(f"SUCCESS: Connected with password='{p}'")
            found = True
            conn.close()
            break
    except mysql.connector.Error as e:
        print(f"Password '{p}': {e.msg}")

if not found:
    print("Could not match standard password. A custom MySQL password is set.")

