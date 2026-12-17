from fastapi import FastAPI
import psycopg2

app = FastAPI() 

connection = psycopg2.connect(
host = 'localhost', 
port = '5432',   
database = 'postgres', 
user = 'postgres',  
password = 'nandan'
)
# creating an constructor with help of the object - most important object
# DEMO API 
# @app.get('/users')
# def get_users():
#     return {'message':'Welcome'}

# Get all students
@app.get('/students')
def get_all_students():
    cursor = connection.cursor()  # right side cursor - method , left side cursor - variable
    cursor.execute('SELECT *FROM students')
    rows = cursor.fetchall()
    print(rows)  #[(102, 'ELON', 'React'), (101, 'Steve Jobs', 'AI')] - In list format
    result=[]
    for row in rows :
    #for convention : print in dictonary (not touple) so that it can be show as json on browser

        result.append({
		'id':row[0],
		'name':row[1],
		'course':row[2]
        })
    return result