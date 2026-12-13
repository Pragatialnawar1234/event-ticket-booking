from datetime import datetime,timedelta
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base,engine
client=TestClient(app)
def setup_function(): Base.metadata.drop_all(engine); Base.metadata.create_all(engine)
def test_register_login_and_duplicate_email():
    data={'email':'one@example.com','password':'secret123'}
    assert client.post('/api/auth/register',json=data).status_code==201
    assert client.post('/api/auth/register',json=data).status_code==409
    assert 'access_token' in client.post('/api/auth/login',json=data).json()
def test_auth_required_for_booking(): assert client.post('/api/events/1/book',json={'tickets':1}).status_code==401
def test_ticket_count_must_be_positive():
    client.post('/api/auth/register',json={'email':'a@b.com','password':'secret123'})
    t=client.post('/api/auth/login',json={'email':'a@b.com','password':'secret123'}).json()['access_token']
    assert client.post('/api/events/1/book',json={'tickets':0},headers={'Authorization':f'Bearer {t}'}).status_code==422
