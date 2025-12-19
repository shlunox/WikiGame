from sqlalchemy import Column, Integer, String, Text
from database import Base

class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    rarity = Column(String, nullable=True)
    image_url = Column(String, nullable=True)
    price = Column(Integer, nullable=True)