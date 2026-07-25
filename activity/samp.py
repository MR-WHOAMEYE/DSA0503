"""Create the Department Table (Parent Table) with attributes Department_ID
INTEGER PRIMARY KEY, Department_Name TEXT 
2. Create the Student Table (Child Table) with the following attributes:
Student_ID INTEGER PRIMARY KEY,
Name TEXT,
Age INTEGER,
Department_ID INTEGER,
CGPA REAL,
FOREIGN KEY (Department_ID) REFERENCES Department(Department_ID) """
import sqlite3 as sl
db=sl.connect('my-test.db')
c=db.cursor()
query1 = """CREATE TABLE IF NOT EXISTS Department(Department_ID INTEGER PRIMARY KEY,Department_Name TEXT)"""
query2 = """CREATE TABLE IF NOT EXISTS Student(Student_ID INTEGER PRIMARY KEY,Name TEXT,Age INTEGER,Department_ID INTEGER,CGPA REAL,FOREIGN KEY (Department_ID) REFERENCES Department(Department_ID))"""
query3 = """SELECT * FROM Student"""
c.execute(query1)
c.execute(query2)
c.executemany("INSERT INTO Department(Department_ID,Department_Name) VALUES(?,?)",[(1,'CSE'),(2,'ECE'),(3,'MECH')])
c.executemany("INSERT INTO Student(Student_ID,Name,Age,Department_ID,CGPA) VALUES(?,?,?,?,?)",[(1,'John',20,1,9.5),(2,'Alice',21,2,8.8),(3,'Bob',22,1,7.2),(4,'Eve',23,3,7.9)])
print("3.Display students from CSE department:")
result=c.execute("SELECT * FROM Student where Department_ID=1")
for row in result:
    print(row)
print("4.Count students in each department:")
r1=c.execute("SELECT d.Department_Name, COUNT(s.Student_ID) AS Student_Count FROM Department as d, Student as s WHERE d.Department_ID = s.Department_ID GROUP BY d.Department_Name")
for row in r1:
    print(row)
print("5.Update the department of a student:")
c.execute("UPDATE Student SET Department_ID = 2 WHERE Student_ID = 1")
print("6.Delete a department :")
c.execute("DELETE FROM Department WHERE Department_ID = 3")
print("Display the student name, students department and CGPA if the students CGPA is greater than 8.")
c.execute("SELECT s.Name, d.Department_Name, s.CGPA FROM Student as s JOIN Department as d ON s.Department_ID = d.Department_ID WHERE s.CGPA > 8")
for row in c.fetchall():
    print(row)




