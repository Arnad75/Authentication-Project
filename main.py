# Importing Libraries
from fastapi import FastAPI
from fastapi.responses import HTMLResponse   
from fastapi import Form
import sqlite3
from passlib.context import CryptContext
from starlette.middleware.sessions import SessionMiddleware
from fastapi import Request



# Initializing the FastAPI app
app = FastAPI()
app.add_middleware(
    SessionMiddleware,
    secret_key="mysecretkey"
)


#_____________________________________________________________________________________________________________________________________________________
#--------------------------------------------------------------------------------  DATABASE CODE ----------------------------------------------------- 
#Connecting DataBase
connection = sqlite3.connect("users.db", check_same_thread=False)

cursor = connection.cursor()


# Creating User Table

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    password TEXT
)
""")

pwd_context = CryptContext(schemes=["bcrypt"],
                           deprecated="auto"
)

connection.commit()



#--------------------------------------------------------------------------------  DATABASE CODE  ----------------------------------------------------
#_____________________________________________________________________________________________________________________________________________________


#_____________________________________________________________________________________________________________________________________________________
#--------------------------------------------------------------------------------  API CODE  ---------------------------------------------------------

# Initializing the Endpoints
@app.get("/")
def home():
    return {"message": "My auth system begins here"}


@app.get("/about")
def about():
    return {"message": "this is the about route"}

@app.get("/login", response_class=HTMLResponse)
def login_page():
    return """
    <h1> Login Page</h1>
    <form action="/login" method="POST">

        <input type="text" name="username" placeholder="Enter Username">
        <input type="password" name="password" placeholder="Enter Password">
        <button>Login</button>

    </form>
    """

@app.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...)):

    cursor.execute(
        "SELECT * FROM users WHERE username = ?",
        (username,)
    )

    user = cursor.fetchone()
    
    if user is None:
        return {
            "error": "User does not exist"
        }
    
    stored_hashed_password = user[2]

    password_correct = pwd_context.verify(password, stored_hashed_password)

    if password_correct:
        request.session["user_id"] = user[0]

        print(request.session)

        return{"message": "Login Successfull"
        }
    
    return{
        "message": "Invalid Password"
    }

@app.get("/logout", response_class=HTMLResponse)
def logout_page(request: Request):

    if not (request.session):
        return """
        <h1> No active sessions to log you out from</h1>
        """
    
    else:
        return """
        <h1> Logout Page</h1>
        <form action="/logout" method="POST">
            <button>Log Out</button>
        </form>
        """


@app.post("/logout")
def logout(request: Request):

    request.session.clear()

    return{
        "message": "You Are Now Now Logged Out"
    }




@app.get("/signup", response_class=HTMLResponse)
def signup_page():
    return """  
    <h1>SignUp Page</h1>

    <form action="/signup" method="POST">
        <input type="text" name="username" placeholder="Enter A Username">
        <input type="text" name="password" placeeholder="Enter A Strong Password">
        <button>SignUp</button>
            
    </form>
    """

@app.post("/signup")
def signup(username: str = Form(...), password: str = Form(...)):
    
    if len(password) > 72:
        return{
            "error": "password length too long"
        }
    
    hashed_password = pwd_context.hash(password)

    cursor.execute(
        "INSERT INTO users(username, password) VALUES (?, ?)",
        (username, hashed_password)
    )

    connection.commit()
    print("User saved to database")

    return {
        "message": "User created succesfully"
    }

@app.get("/profile")
def profile(request: Request):

    if not (request.session):

        return{
            "you Need To Login First"
        }

    user_id = request.session.get("user_id")

    cursor.execute(
        "SELECT username FROM users WHERE id = ?",
        (user_id,)
    )
    user = cursor.fetchone()

    user_name = user[0]

    return{
        "user_id": user_id,
        "user_name": user_name
    }


#--------------------------------------------------------------------------------  API CODE  ---------------------------------------------------------
#_____________________________________________________________________________________________________________________________________________________


