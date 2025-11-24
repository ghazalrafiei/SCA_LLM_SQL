from database import Database
if __name__ == '__main__':
    db = Database()
    schema = db.schema_summary()
    print("Database Schema:")
    print(schema)
    db.close()

    #print the records in the users table
    db = Database()
    result = db.execute("SELECT * FROM users;")
    if result.ok:
        print("Users table records:")
        for row in result.rows:
            print(row)
    else:
        print("Error querying users table:", result.error)