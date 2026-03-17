import argparse
from scraper.browser import OkBrowser
from collectors import profile, friends
from visualization.graph import build_html_graph
from report.exporter import export_text_dossier
from report.renderer import render_console_dossier  # Импортируем наш новый рендерер
from rich.console import Console
from rich.panel import Panel

console = Console()

def main():
    parser = argparse.ArgumentParser(description="OK OSINT Tool")
    parser.add_argument("--user", required=True, help="ID пользователя")
    parser.add_argument("--deep", type=str, default="0", help="Количество друзей для проверки: число или 'all'")
    args = parser.parse_args()

    TARGET_ID = args.user

    console.print(Panel.fit(f" [bold cyan]OK OSINT Tool[/bold cyan] | Цель:[yellow]{TARGET_ID}[/yellow] ", border_style="cyan"))

    ok_browser = OkBrowser(headless=False)
    
    try:
        # 1. ЗАПУСК И АВТОРИЗАЦИЯ
        page = ok_browser.start()
        ok_browser.login()
        
        # 2. СБОР ДАННЫХ ПРОФИЛЯ
        user_info = profile.get_profile_info(page, TARGET_ID)
        
        # 3. СБОР ДРУЗЕЙ ЦЕЛИ
        target_profile_url = f"https://ok.ru/profile/{TARGET_ID}"
        user_friends = friends.get_friends(page, target_profile_url)
        console.print(f"[bold green][+][/bold green] Найдено друзей: {len(user_friends)}")

        # 4. ПОИСК ВНУТРЕННИХ СВЯЗЕЙ (Глубокий анализ)
        cross_links =[]
        deep_limit = len(user_friends) if args.deep.lower() == 'all' else int(args.deep) if args.deep.isdigit() else 0

        if deep_limit > 0 and user_friends:
            console.print(f"\n[bold magenta]=== ЗАПУСК ГЛУБОКОГО АНАЛИЗА (Лимит: {deep_limit} друзей) ===[/bold magenta]")
            friends_to_check = user_friends[:deep_limit]
            target_friends_urls = [f['url'] for f in user_friends]

            for current_friend in friends_to_check:
                console.print(f"\n[~] Анализируем окружение: {current_friend['name']}")
                their_friends = friends.get_friends(page, current_friend['url'])
                
                for their_f in their_friends:
                    if their_f['url'] in target_friends_urls and their_f['url'] != current_friend['url']:
                        cross_links.append((current_friend['name'], their_f['name']))
                        console.print(f"[bold green]  -> Найдена связь:[/bold green] {current_friend['name']} <-> {their_f['name']}")

        # =========================================================
        # 5. ГЕНЕРАЦИЯ ОТЧЕТОВ (Вся визуализация унесена в модули!)
        # =========================================================
        
        # Вывод в консоль
        render_console_dossier(user_info, user_friends, cross_links)
        
        # Сохранение текстового файла
        export_text_dossier(TARGET_ID, user_info, user_friends, cross_links)
        
        # Построение интерактивного графа
        build_html_graph(user_info['name'], user_friends, cross_links)
        
    except Exception as e:
        console.print(f"[bold red][!] Критическая ошибка:[/bold red] {e}")
    finally:
        ok_browser.close()

if __name__ == "__main__":
    main()