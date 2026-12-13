from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base
class User(Base):
    __tablename__='users'
    id=Column(Integer,primary_key=True); email=Column(String,unique=True,index=True); password_hash=Column(String); role=Column(String,default='user')
class Event(Base):
    __tablename__='events'
    id=Column(Integer,primary_key=True); code=Column(String,unique=True,index=True); name=Column(String); venue=Column(String); category=Column(String); starts_at=Column(DateTime); price=Column(Float); seats_available=Column(Integer)
class Booking(Base):
    __tablename__='bookings'
    id=Column(Integer,primary_key=True); user_id=Column(Integer,ForeignKey('users.id')); event_id=Column(Integer,ForeignKey('events.id')); tickets=Column(Integer); total_price=Column(Float); booked_at=Column(DateTime); status=Column(String,default='confirmed')
    event=relationship('Event')
