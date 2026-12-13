from datetime import datetime, timedelta
from fastapi import FastAPI, Depends, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr, Field
from passlib.context import CryptContext
from jose import jwt, JWTError
from .database import Base, engine, get_db
from .models import User, Event, Booking

Base.metadata.create_all(bind=engine)
app=FastAPI(title='Event Ticket Booking API')
app.add_middleware(CORSMiddleware,allow_origins=['http://localhost:5173'],allow_methods=['*'],allow_headers=['*'])
PWD=CryptContext(schemes=['bcrypt'],deprecated='auto'); SECRET='replace-this-secret-in-production'; ALG='HS256'
class AuthIn(BaseModel): email:EmailStr; password:str=Field(min_length=6)
class EventIn(BaseModel): code:str; name:str; venue:str; category:str; starts_at:datetime; price:float=Field(ge=0); seats_available:int=Field(ge=0)
class CountIn(BaseModel): tickets:int=Field(ge=1)
class SeatsIn(BaseModel): seats:int=Field(ge=1)
def token(u): return jwt.encode({'sub':str(u.id),'role':u.role,'exp':datetime.utcnow()+timedelta(hours=8)},SECRET,algorithm=ALG)
def who(authorization:str=Header(None),db:Session=Depends(get_db)):
    if not authorization or not authorization.startswith('Bearer '): raise HTTPException(401,'Authentication required')
    try: p=jwt.decode(authorization[7:],SECRET,algorithms=[ALG]); u=db.get(User,int(p['sub']))
    except (JWTError,ValueError): u=None
    if not u: raise HTTPException(401,'Invalid token')
    return u
def admin(u:User=Depends(who)):
    if u.role!='admin': raise HTTPException(403,'Admin only')
    return u
@app.get('/')
def health(): return {'status':'ok','service':'Event Ticket Booking API'}
@app.post('/api/auth/register',status_code=201)
def register(x:AuthIn,db:Session=Depends(get_db)):
    if db.query(User).filter_by(email=x.email).first(): raise HTTPException(409,'Email already registered')
    u=User(email=x.email,password_hash=PWD.hash(x.password)); db.add(u); db.commit(); db.refresh(u); return {'id':u.id,'email':u.email}
@app.post('/api/auth/login')
def login(x:AuthIn,db:Session=Depends(get_db)):
    u=db.query(User).filter_by(email=x.email).first()
    if not u or not PWD.verify(x.password,u.password_hash): raise HTTPException(401,'Invalid credentials')
    return {'access_token':token(u),'token_type':'bearer','role':u.role}
@app.get('/api/events')
def events(db:Session=Depends(get_db)): return db.query(Event).filter(Event.starts_at>datetime.now()).order_by(Event.starts_at).all()
@app.get('/api/events/search')
def search(name:str='',venue:str='',category:str='',db:Session=Depends(get_db)):
    q=db.query(Event).filter(Event.starts_at>datetime.now())
    if name:q=q.filter(Event.name.ilike(f'%{name}%'))
    if venue:q=q.filter(Event.venue.ilike(f'%{venue}%'))
    if category:q=q.filter(Event.category.ilike(f'%{category}%'))
    return q.all()
@app.post('/api/events',status_code=201)
def create(x:EventIn,db:Session=Depends(get_db),_:User=Depends(admin)):
    if db.query(Event).filter_by(code=x.code).first(): raise HTTPException(409,'Event code already exists')
    e=Event(**x.model_dump()); db.add(e); db.commit(); db.refresh(e); return e
@app.put('/api/events/{eid}')
def update(eid:int,x:EventIn,db:Session=Depends(get_db),_:User=Depends(admin)):
    e=db.get(Event,eid)
    if not e: raise HTTPException(404,'Event not found')
    if db.query(Event).filter(Event.code==x.code,Event.id!=eid).first(): raise HTTPException(409,'Event code already exists')
    for k,v in x.model_dump().items(): setattr(e,k,v)
    db.commit(); db.refresh(e); return e
@app.delete('/api/events/{eid}',status_code=204)
def delete(eid:int,db:Session=Depends(get_db),_:User=Depends(admin)):
    e=db.get(Event,eid)
    if not e: raise HTTPException(404,'Event not found')
    if db.query(Booking).filter_by(event_id=eid).first(): raise HTTPException(409,'Event has booking history')
    db.delete(e); db.commit()
@app.post('/api/events/{eid}/add-seats')
def add_seats(eid:int,x:SeatsIn,db:Session=Depends(get_db),_:User=Depends(admin)):
    e=db.get(Event,eid)
    if not e: raise HTTPException(404,'Event not found')
    e.seats_available+=x.seats; db.commit(); return {'seats_available':e.seats_available}
@app.post('/api/events/{eid}/book',status_code=201)
def book(eid:int,x:CountIn,db:Session=Depends(get_db),u:User=Depends(who)):
    e=db.query(Event).filter_by(id=eid).with_for_update().first()
    if not e: raise HTTPException(404,'Event not found')
    if e.starts_at<=datetime.now(): raise HTTPException(400,'Event has already started')
    if x.tickets>e.seats_available: raise HTTPException(400,'Not enough seats available')
    e.seats_available-=x.tickets; b=Booking(user_id=u.id,event_id=e.id,tickets=x.tickets,total_price=e.price*x.tickets,booked_at=datetime.now(),status='confirmed'); db.add(b); db.commit(); db.refresh(b); return b
@app.get('/api/bookings/me')
def mine(db:Session=Depends(get_db),u:User=Depends(who)): return db.query(Booking).filter_by(user_id=u.id).order_by(Booking.booked_at.desc()).all()
@app.post('/api/bookings/{bid}/cancel')
def cancel(bid:int,db:Session=Depends(get_db),u:User=Depends(who)):
    b=db.get(Booking,bid)
    if not b: raise HTTPException(404,'Booking not found')
    if b.user_id!=u.id: raise HTTPException(403,'You can only cancel your own booking')
    if b.status=='cancelled': raise HTTPException(400,'Booking already cancelled')
    if b.event.starts_at<=datetime.now(): raise HTTPException(400,'Event has started')
    b.status='cancelled'; b.event.seats_available+=b.tickets; db.commit(); return {'status':'cancelled'}
