import sqlite3

sql = """UPDATE toilets SET cleanliness=?,safety=?,usability=?,water=?,lighting=?,soap=?,
accessibility=?,overall=?,status=?,verification_status=?,verified_by=?,verified_at=?,verification_expiry=?
WHERE id=?"""

params = (89,78,84,1,0,1,1,81.2,"Good","Verified","Test Officer","2026-08-11T12:00","2027-02-07",1)

assert sql.count("?") == 14
assert len(params) == 14

db = sqlite3.connect(":memory:")
cur = db.cursor()
cur.execute("""CREATE TABLE toilets(
id INTEGER PRIMARY KEY, cleanliness REAL, safety REAL, usability REAL, water INTEGER,
lighting INTEGER, soap INTEGER, accessibility INTEGER, overall REAL, status TEXT,
verification_status TEXT, verified_by TEXT, verified_at TEXT, verification_expiry TEXT)""")
cur.execute("""INSERT INTO toilets VALUES
(1,50,50,50,0,0,0,0,60,'Pending Verification','Pending',NULL,NULL,NULL)""")
cur.execute(sql, params)
result = cur.execute("""SELECT verification_status,verified_by,verification_expiry
                        FROM toilets WHERE id=1""").fetchone()
assert result == ("Verified","Test Officer","2027-02-07")
db.close()
print("Verification SQL self-test: PASS")
