from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# 1. Database URL for XAMPP
# Format: mysql+pymysql://user:password@host:port/database_name
SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:@127.0.0.1:3306/tahfiz_db"

# 2. Create the Engine
# 'echo=True' will show the SQL commands in your terminal (great for learning!)
engine = create_engine(SQLALCHEMY_DATABASE_URL, echo=True)

# 3. Create a Session factory
# This is what we use to actually "talk" to the DB
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. The Base class
# All our tables will inherit from this class
Base = declarative_base()