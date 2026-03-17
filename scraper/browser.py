import os
from playwright.sync_api import sync_playwright
from config import config
from rich.console import Console

console = Console()

# Файл, где будут храниться наши куки и сессия
SESSION_FILE = "session.json"

class OkBrowser:
    def __init__(self, headless=False):
        self.headless = headless
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

    def start(self):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=self.headless)
        
        if os.path.exists(SESSION_FILE):
            console.print("[bold green][+][/bold green] Найдена сохраненная сессия. Загружаем...")
            self.context = self.browser.new_context(storage_state=SESSION_FILE)
        else:
            self.context = self.browser.new_context()
            
        self.page = self.context.new_page()

        # === ОПТИМИЗАЦИЯ СКОРОСТИ ===
        # Блокируем картинки, медиа и шрифты. Страницы будут грузиться в разы быстрее!
        def intercept_route(route):
            if route.request.resource_type in["image", "media", "font"]:
                route.abort()
            else:
                route.continue_()
                
        self.page.route("**/*", intercept_route)
        # ===========================

        console.print("[bold green][+][/bold green] Браузер запущен (режим турбо: картинки отключены).")
        return self.page

    def login(self):
        """Выполняет авторизацию или пропускает её, если куки валидны"""
        console.print(f"[bold yellow][*][/bold yellow] Переход на {config.BASE_URL}...")
        self.page.goto(config.BASE_URL)

        # 2. ПРОВЕРЯЕМ: есть ли на странице поле для ввода логина?
        # Если его нет, значит мы уже авторизованы!
        if self.page.locator(config.SELECTORS["login_email"]).count() == 0:
            console.print("[bold green][+][/bold green] Авторизация не требуется (мы уже в системе через сессию)!")
            return # Выходим из функции, логиниться не надо
        else:
            console.print("[bold yellow][*][/bold yellow] Ввод учетных данных...")
            self.page.locator(config.SELECTORS["login_email"]).fill(config.LOGIN)
            self.page.wait_for_timeout(500)
            self.page.locator(config.SELECTORS["login_password"]).fill(config.PASSWORD)
            self.page.wait_for_timeout(500)

            console.print("[bold yellow][*][/bold yellow] Нажимаем Enter...")
            self.page.locator(config.SELECTORS["login_password"]).press("Enter")

            console.print("[bold cyan][~][/bold cyan] Ждем загрузки страницы после входа (20 секунд)...")
            # Если при первом входе вылезет капча, у тебя будет 20 секунд её решить
            self.page.wait_for_timeout(20000) 

        # 3. СОХРАНЯЕМ СЕССИЮ после успешного входа
        self.context.storage_state(path=SESSION_FILE)
        console.print("[bold green][+][/bold green] Сессия сохранена в файл. В следующий раз вход будет мгновенным!")

    def close(self):
        """Закрывает браузер"""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        console.print("[bold red][-][/bold red] Браузер закрыт.")