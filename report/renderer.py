from rich.console import Console

console = Console()

def render_console_dossier(user_info, friends, cross_links):
    """
    Выводит красиво отформатированное досье прямо в терминал
    """
    console.print("\n[bold magenta]=== ИТОГОВОЕ ДОСЬЕ ===[/bold magenta]")
    console.print(f"Имя: [bold]{user_info['name']}[/bold]\n")

    # --- СТАТИСТИКА ---
    console.print("[bold cyan][Статистика][/bold cyan]")
    console.print(f"  {'Подписчики':<18} {user_info['stats']['subscribers']}")
    console.print(f"  {'Онлайн':<18} {user_info['stats']['online']}")
    device_str = f" {user_info['stats']['device']}" if user_info['stats']['device'] else ""
    console.print(f"  {'Последний визит':<18} {user_info['stats']['last_visit']}{device_str}\n")

    # --- ПРИВАТНОСТЬ ---
    console.print("[bold cyan][Приватность][/bold cyan]")
    console.print(f"  {'Закрытый профиль':<18} {user_info['privacy']['is_closed']}")
    console.print(f"  {'Верифицирован':<18} {user_info['privacy']['is_verified']}")
    console.print(f"  {'Скрыт от поиска':<18} {user_info['privacy']['hidden_from_search']}\n")

    # --- О СЕБЕ ---
    console.print("[bold cyan][Раздел 'О себе'][/bold cyan]")
    if user_info['about']:
        for fact in user_info['about']:
            console.print(f"  - {fact}")
    else:
        console.print("  [dim]Данные отсутствуют[/dim]")
        
    # --- СОЦИАЛЬНЫЙ ГРАФ ---
    console.print(f"\n[bold cyan][Социальный граф][/bold cyan]")
    console.print(f"  {'Всего друзей':<18} {len(friends)}")
    console.print(f"  {'Внутренних связей':<18} {len(cross_links) // 2}\n")