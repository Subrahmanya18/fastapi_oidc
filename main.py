from fastapi import FastAPI
import dotenv
from authlib.integrations.starlette_client import OAuth
import os
from starlette.middleware.sessions import SessionMiddleware
from starlette.requests import Request 
import logging
import json
from logging.config import dictConfig
from datetime import datetime

dotenv.load_dotenv()

class JsonFormatter(logging.Formatter):
    def format(self, record):
        log_record = {
            "level": record.levelname,
            "timestamp": datetime.utcnow().isoformat(),
            "logger": record.name,
            "module": record.module,
            "line": record.lineno,
            "message": record.getMessage()
        }

        # Add exception info if available
        if record.exc_info:
            log_record["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_record)

log_config = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "json":{
            "()": JsonFormatter
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "level": "DEBUG",
            "formatter": "json",
            "stream": "ext://sys.stdout",
        },
        "rotating_file": {  # This is the handler name
            "class": "logging.handlers.RotatingFileHandler",
            "level": "INFO",
            "formatter": "json",
            "filename": "fastapi.log",
            "maxBytes": 10485760,  # 10 MB
            "backupCount": 5,
        },
    },
    "loggers": {
        "app": {"handlers": ["console", "rotating_file"], "level": "DEBUG", "propagate": True},
    },
    "root": {"handlers": ["console", "rotating_file"], "level": "DEBUG"},
}

dictConfig(log_config)

logger = logging.getLogger(__name__)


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
    logger.info('Hitting main')
    return({'message': 'Hello from fastapi'})


@app.get('/login')    
async def login(request: Request):
    logger.info('Login requested')
    msft = oauth.create_client('Microsoft')
    redirect_uri = os.environ.get('REDIRECT_URI')
    return await msft.authorize_redirect(request, redirect_uri)

@app.get('/callback')                                 
async def auth_callback(request: Request):
    logger.info('Callback received')
    msft = oauth.create_client('Microsoft')
    token = await msft.authorize_access_token(request)
    user = token.get("userinfo")
    return {"user": user, "token": token}

@app.get('/health')
async def health_check(request:Request):
    logger.info('Health check')
    return {'Health': "OK"}
