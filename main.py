from fastapi import FastAPI, HTTPException  
import psycopg2 
from pydantic import BaseModel
from dotenv import load_dotenv
import os 
load_dotenv()   


from fastapi.middleware.cors import CORSMiddleware
app = FastAPI()

# List of frontend URLs allowed to access backend

# Add CORS middleware to FastAPI
app.add_middleware(
    CORSMiddleware,

    # Allow requests only from these frontend origins
    allow_origins= ["*"],

    # Allow cookies and authentication credentials
    allow_credentials=False,

    # Allow all HTTP methods (GET, POST, PUT, PATCH, DELETE, etc.)
    allow_methods=["*"],

    # Allow all request headers (Authorization, Content-Type, etc.)
    allow_headers=["*"]
)

# Home route
@app.get("/")
def home():
    return {"message": "FastAPI server is running"} 

#FOR LOCAL DATABASE
# connection = psycopg2.connect(
# host = 'localhost', 
# port = '5432',   
# database = 'postgres', 
# user = 'postgres',  
# password = 'nandan'
# )
# creating an constructor with help of the object - most important object
# DEMO API 
# @app.get('/users')
# def get_users():
#     return {'message':'Welcome'}

connection = psycopg2.connect(os.getenv('DATABASE_URL'))

class Student(BaseModel):
    id : int = None
    name : str = None
    course : str = None 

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

    cursor.close()
    return result



# now it's time to create one more API route

# get single student 
@app.get('/students/{id}')
def get_single_student(id :int):
    try:
        print(type(id))
        cursor=connection.cursor()
        cursor.execute('SELECT * FROM students WHERE id=%s',(id,)) #first parameter of the execute funtion = %s
    # value of %s given in touple as the second parameter = (id,))


    #this will return only 1 row
        row = cursor.fetchone()   # fetchone will return only single touple
        cursor.close()
        return {
        'id':row[0],
        'name':row[1],
        'course':row[2]
    }
# DAY : 5
    except : 
        raise HTTPException(status_code=404, detail='ID Not Found')    
    
# Create a post request
# @app.post('/students')
# def create_student_record(student): # if we have to insert the data we have to convert in dictionary ( json we wrote in postman but it's not allowed) 
#     print(student)

@app.post('/students')
def create_student_record(student:Student):
    try:
        cursor=connection.cursor() # if we have to insert the data we have to convert in dictionary ( json we wrote in postman but it's not allowed) 
        print(student.id, student.name, student.course)
# with the help of pydantic library and (student:dict): it becomes successful
        cursor.execute('INSERT INTO students VAlUES(%s,%s,%s)',(student.id, student.name, student.course))
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=201,detail='Student record successfully submitted!')


## handel duplicate id insertion - psyopg2 IntegrityError
    except psycopg2.IntegrityError:
        connection.rollback()
        cursor.close()
        raise HTTPException(status_code=400, detail='ID Already Exsit')

# REPLACE/UPDATE ENTIRE STUDENT RECORD ---------------PUT METHOD-----------
@app.put('/students/{id}')
def update_student_record(id: int, student: Student):      # here body is student:Student class object
    try :
        cursor = connection.cursor()
        cursor.execute('UPDATE students SET id=%s,name=%s,course=%s WHERE id=%s',(student.id,student.name,student.course,id)) # here in last just id because it is a path parameter because there is a where condition so use path parameter
        if(cursor.rowcount == 0):
            cursor.close()
        raise HTTPException(status_code=404, detail ='Invalid ID !!')
        connection.commit()
        return HTTPException(status_code=200,detail='Record Updated Successfully !!!')
    except psycopg2.IntegrityError:
        raise HTTPException(status_code=400, detail='New ID is already Exists !!')

### PATCH METHOD : PARTIAL UPDATE

@app.patch('/students/{id}')
def partial_update(id: int, student: Student):
    cursor=connection.cursor()
    if(student.name != None):
        cursor.execute('UPDATE students SET name=%s WHERE id=%s',(student.name,id))
    if(student.id != None):
        cursor.execute('UPDATE students SET id=%s WHERE id=%s',(student.id,id))
    if(student.course != None):
        cursor.execute('UPDATE students SET course=%s WHERE id=%s',(student.course,id))
    if(cursor.rowcount == 0):
        cursor.close()
        raise HTTPException(status_code=404, detail ='Invalid ID !!')
    connection.commit()
    cursor.close()
    raise HTTPException(status_code=200, detail='Record partially Updated')
    

## DELETE METHOD

@app.delete('/students/{id}')
def delete_record(id: int):
    cursor=connection.cursor()
    cursor.execute(
        'DELETE FROM students WHERE id=%s',(id,))
    connection.commit() # because we did changes in database 
    if (cursor.rowcount==0):
        raise HTTPException(status_code=404, detail='INVALID ID')
    cursor.close()
    raise HTTPException(status_code=200, detail ='Record Deleted Successfully!')    