from fastapi import FastAPI , Path , Depends , HTTPException
from pydantic import BaseModel , Field 
from typing import Annotated , List
from sqlalchemy import create_engine , Column , Integer , Boolean , String 
from sqlalchemy.orm import declarative_base , sessionmaker , Session

app = FastAPI()

database_url = "sqlite:///./test.db"

engine = create_engine(
    database_url,
    connect_args={"check_same_thread":False}
)

sessionLocal = sessionmaker(bind=engine)

Base = declarative_base()

class Todo(Base):
    __tablename__ = 'todos'
    id = Column(Integer,primary_key=True, index=True)
    task = Column(String)
    iscomplited = Column(Boolean,default=False)

class Todos(BaseModel):
    task:Annotated[str,Field(...,min_length=1)]
    iscomplited:Annotated[bool,Field(default=False)]

class TodoResponse(BaseModel):
    id: int
    task: str
    iscomplited: bool

    model_config = {
        "from_attributes": True
    }

def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()

Base.metadata.create_all(bind=engine)

@app.get('/')
def home():
    return {
        'message':'This is a TO DO API..'
    }
     
@app.post('/todo')
def create_todo(todo:Todos,db:Annotated[Session,Depends(get_db)]):
    new_todo = Todo(task=todo.task,iscomplited=todo.iscomplited)
    db.add(new_todo)
    db.commit()
    db.refresh(new_todo)
    return {
        'message':'Todo Insert Successfuly..'
    }
    
@app.get('/todo',response_model=List[TodoResponse])
def get_todo(db:Annotated[Session,Depends(get_db)]):
    result = db.query(Todo).all()
    if not result:
        raise HTTPException(
            status_code=404,
            detail="Todo not found"
        )
    return result

@app.get('/todo/{id}')
def get_todo_id(id:Annotated[int,Path(...,gt=0)],db:Annotated[Session,Depends(get_db)]):
    result = db.query(Todo).filter(Todo.id==id).first()
    if not result:
        raise HTTPException(
            status_code=404,
            detail="Todo not found"
        )
    return result
    
@app.put('/todo/{id}')
def update_todo(id:Annotated[int,Path(...,gt=0)],update_todo:Todos,db:Annotated[Session,Depends(get_db)]):
    result = db.query(Todo).filter(Todo.id==id).first()
    if not result:
        raise HTTPException(
            status_code=404,
            detail="Todo not found"
        )
    result.task = update_todo.task
    result.iscomplited = update_todo.iscomplited
    db.commit()
    db.refresh(result)
    return {
        'message':'Todo Updated'
    }
    
@app.delete('/todo/{id}')
def delete_todo(id:Annotated[int,Path(...,gt=0)],db:Annotated[Session,Depends(get_db)]):
    result = db.query(Todo).filter(Todo.id==id).delete(synchronize_session=False)
    if not result:
        return {
            'message':'Something is Wrong..'
        }
    db.commit()
    return {
        'message':'Todo Deleted..'
    }
    

