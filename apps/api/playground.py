from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI()

@app.get('/hello')
async def hello():
    return {"message": 'hello'}

@app.get('/models/{model_id}')
async def get_model(model_id:str, verbose:bool =False):
    return {'model_id':model_id,'verbose':verbose}


class ChatRequest(BaseModel):
    prompt: str = Field(min_length=1)
    temprature: float = Field(0.7, ge=0, lt=2)


@app.post('/echo')
def echo(body : ChatRequest):
    return {"you_said": body.prompt, "temperature": body.temperature}