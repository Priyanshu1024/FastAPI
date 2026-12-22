from fastapi import FastAPI, HTTPException, Path, Query 
from pydantic import BaseModel , Field , EmailStr , field_validator ,computed_field
import json
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



@app.get("/")
def home():
    return {"message": "Hello, FastAPI!"}



with open("students.json", "r") as file:
    data = json.load(file)

def load_data():
    with open("students.json","r") as file:
        return json.load(file)


def save_data(data):
    with open("students.json" , "w") as file:
        json.dump(data , file  , indent=4)

students = data["students"]

@app.get("/students")
def get_students():
    return students



@app.get("/students_filter")

def students_filter(course : str =Query(None , description="show only students in the course")):
    filter = []
    for student in students:
        if student["course"].lower() == course.lower():
            filter.append(student)
    return filter






@app.get("/student/{id}")
def get_by_id(id : int):
    data = load_data()
    for s in data["students"]:
        if s["id"] == id:
            return s

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )
        


SORT_FIELDS = ["marks", "age", "name"]
SORT_ORDER  = ["asc", "desc"]


@app.get('/sort')
def sort_students(
    sort_by : str = Query(None, description="Sort by marks, name, age",
    examples=["marks"]),
    order : str = Query("asc", description="asc or desc", examples=["asc", "desc"])
):
    if sort_by == None :
        sort_by == "marks"
    if sort_by not in SORT_FIELDS:
        raise HTTPException(
            status_code=404,
            detail=f"Invalid sort_by '{sort_by}, Choose from {SORT_FIELDS}"
        )

    if order not in SORT_ORDER:
        raise HTTPException(
            status_code=404,
            detail=f"Invalid order '{order}. Choose from {SORT_ORDER}"
        )
    data = load_data()
  
   
        
    students_list = data["students"]
    reverse = (order == "desc")

    sorted_students = sorted(students_list , key= lambda s: s[sort_by] , reverse=reverse)

    return sorted_students


@app.get("/paginate")
def paginate(skip : int = Query(default=0 , ge=0 ,description="Number of items to skip")
             ,limit : int = Query(default=2  ,ge=2 , le=len(students), description="Max items to return")):
    
    data = load_data()   
    students_list = data["students"]
    return{
        "skip" : skip,
        "limit" : limit,
        "total_students" : limit,
        "students" : students_list[skip : skip + limit]
    }


class student(BaseModel):
    name : str = Field(... , min_length=2 , max_length=20)
    age : int = Field(... , gt=0 , lt=100)
    marks : int = Field(... , gt=0 , le=100)
    course : str  =  "python"
    id : int = Field(... , examples=[10 , 20 , 30])
    city : str 
    active : bool 

    @field_validator("name")
    @classmethod
    def check_name(cls , value):
        if not value.replace(" " , "").isalpha():
            raise ValueError("name must contain only letters and spaces")
        return value.title()



    @computed_field
    @property
    def grade(self) -> str:
        if self.marks >= 90:
            return "A+"
        elif self.marks >= 70:
            return "A"
        elif self.marks >= 60:
            return "B+"
        else:
            return "C"


@app.post("/create" , status_code=201)
def create_students(student : student):
    data = load_data()
    for s in data["students"]:
        if s["id"] == student.id:
             raise HTTPException(
                        status_code=400,
                        detail="This student id already exists in data "
                        
                    )
    else:
        data["students"].append(student.model_dump())
        save_data(data)
        return {
            "message" : "Created successfully" ,
            "students" : student}



class Student_update(BaseModel):
    name    : str | None = Field(None, min_length=2, max_length=50)
    age     : int | None = Field(None, gt=0, lt=100)
    course  : str | None = Field(None, max_length=50)
    marks   : int | None = Field(None, ge=0, le=100)
    city   : str | None = None
    active : bool | None


@app.put("/update/{id}")
def update_student(
    student_update: Student_update,
    id: int = Path(..., description="The id of the student", example=11)
):
    data = load_data()

    students = data["students"]

    # Find student by ID
    existing = None

    for s in students:
        if s["id"] == id:
            existing = s
            break

    if existing is None:
        raise HTTPException(
            status_code=404,
            detail=f"Student with Id '{id}' not found"
        )

  
    update = student_update.model_dump(exclude_unset=True)


    for key, value in update.items():
        existing[key] = value

    save_data(data)

    return {
        "Message": "Student Updated Successfully",
        "student": existing
    }



@app.delete("/delete/{id}")
def delete_student(
    id : int = Path(... , description="The id of the student to be deleted" , example=11)
):
    data = load_data()
    student_list = data["students"]
    student_found = None
    for student in student_list:
        if student["id"] == id:
            student_found = student

    if student_found == None:
        raise HTTPException(
                    status_code=404,
                    detail=f"student with  id - {id} is not registered in data"
                )
    
    student_list.remove(student_found)

    save_data(data)

    return {
        "Message" : f"Student with id - {id} deleted successfully" , 
        "student" : student_found
    } 
            