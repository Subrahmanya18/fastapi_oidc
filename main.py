from fastapi import FastAPI
import dotenv
from authlib.integrations.starlette_client import OAuth
import os
from starlette.middleware.sessions import SessionMiddleware
from starlette.requests import Request 

dotenv.load_dotenv()

oauth=OAuth()
oauth.register(
    name = 'Microsoft',
    client_id= os.environ.get("CLIENT_ID"),
    client_secret= os.environ.get("SECRET"),
    access_token_url= os.environ.get("ACCESS_TOKEN_URL"),
    access_token_params= None,
    authorize_url= os.environ.get("AUTHORIZE_URL"),
    authorize_params= None,
    api_base_url= os.environ.get("API_BASE_URL"),
    client_kwargs={"scope": "openid profile email"},
    server_metadata_url=os.environ.get("SERVER_METADATA_URL"),
    scope= "openid profile email offline_access",
    )

app = FastAPI()
app.add_middleware(SessionMiddleware, secret_key="secret-string")

@app.get('/')
def main():
    return({'message': 'Hello from fastapi'})


@app.get('/login')    
async def login(request: Request):
    msft = oauth.create_client('Microsoft')
    redirect_uri = os.environ.get('REDIRECT_URI')
    return await msft.authorize_redirect(request, redirect_uri)

@app.get('/callback')                                 
async def auth_callback(request: Request):
    msft = oauth.create_client('Microsoft')
    token = await msft.authorize_access_token(request)
    user = token.get("userinfo")
    return {"user": user, "token": token}
