from pydantic import BaseModel , Field , EmailStr , field_validator ,computed_field
import json
class student(BaseModel):
    name : str = Field(... , min_length=2 , max_length=20)
    age : int = Field(... , gt=0 , lt=100)
    marks : int = Field(... , gt=0 , le=100)
    course : str  =  "python"
    id : int = Field(... , examples=[10 , 20 ])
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









with open("students.json" , "r") as file:
    raw = json.load(file)


for stu in raw["students"]:
    s = student(name=stu["name"],
        age=stu["age"],
        marks=stu["marks"],
        id=str(stu["id"]),
        city=stu["city"],
        active=stu["active"],
        course=stu["course"])
    print(s)
