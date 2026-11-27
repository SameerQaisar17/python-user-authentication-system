import re
from werkzeug.security import generate_password_hash, check_password_hash
from database import add_user, find_user


def register_user(name, email, password):
    name = name.strip()
    email = email.strip().lower()

    if not name or not email or not password:
        return False, "All fields are required."

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return False, "Please enter a valid email address."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    hashed_password = generate_password_hash(password)

    success = add_user(name, email, hashed_password)

    if not success:
        return False, "An account with this email already exists."

    return True, "Registration successful!"


def login_user(email, password):
    email = email.strip().lower()

    user = find_user(email)

    if user and check_password_hash(user["password"], password):
        return user

    return None