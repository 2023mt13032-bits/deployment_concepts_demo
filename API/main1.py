from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {"message": "HIMS API is running"}

# to run : python -m uvicorn main1:app --reload --host 0.0.0.0 --port 8000

#concept
# The browser is the client. It sent a GET request to the endpoint /.
# The server ran home() and sent back JSON.
# @app.get("/") means "when a GET arrives at /, run this function".

#Concept: 
# FastAPI writes this page for you. 
# It's the menu of the API: every endpoint is listed, and you can try each one.