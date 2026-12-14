from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

SQLALCHEMY_DATABASE_URL = 'postgresql://postgres:Phenomenal1234##@localhost/fastapi'


# Engine is responsible for establishing the connection
engine = create_engine(SQLALCHEMY_DATABASE_URL)



sessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)




Base = declarative_base()