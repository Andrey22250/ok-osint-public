import os
from dotenv import load_dotenv

# Загружаем переменные из .env файла
load_dotenv()

class Config:
    LOGIN = os.getenv("OK_LOGIN")
    PASSWORD = os.getenv("OK_PASSWORD")
    BASE_URL = "https://ok.ru"
    
    # Здесь мы будем хранить CSS-селекторы, чтобы легко их менять, 
    # если Одноклассники обновят дизайн.
    SELECTORS = {
        "login_email": 'input[name="st.email"]',
        "login_password": 'input[name="st.password"]',
        "login_button": 'input[data-l="t,sign_in"]',
    }

config = Config()