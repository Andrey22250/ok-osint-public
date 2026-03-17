import os
from datetime import datetime
from rich.console import Console

console = Console()

def export_text_dossier(target_id, user_info, friends, cross_links):
    """
    Генерирует красивый текстовый файл с результатами OSINT-сбора
    """
    filename = f"dossier_{target_id}.txt"
    date_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    report =[]
    report.append("="*55)
    report.append(f" ДОСЬЕ НА ПОЛЬЗОВАТЕЛЯ: {user_info['name']}")
    report.append(f" Сгенерировано: {date_now}")
    report.append("="*55 + "\n")

    report.append(f"ID: {target_id}")
    report.append(f"Ссылка: {user_info['url']}\n")

    # --- СТАТИСТИКА И ПРИВАТНОСТЬ ---
    report.append("[Статистика]")
    report.append(f"  {'Подписчики':<18} {user_info['stats']['subscribers']}")
    report.append(f"  {'Онлайн':<18} {user_info['stats']['online']}")
    device_str = f" {user_info['stats']['device']}" if user_info['stats']['device'] else ""
    report.append(f"  {'Последний визит':<18} {user_info['stats']['last_visit']}{device_str}\n")

    report.append("[Приватность]")
    report.append(f"  {'Закрытый профиль':<18} {user_info['privacy']['is_closed']}")
    report.append(f"  {'Верифицирован':<18} {user_info['privacy']['is_verified']}")
    report.append(f"  {'Скрыт от поиска':<18} {user_info['privacy']['hidden_from_search']}\n")

    # --- ИНФОРМАЦИЯ ---
    report.append("[О себе]")
    if user_info['about']:
        for fact in user_info['about']:
            report.append(f"  • {fact}")
    else:
        report.append("  Информация скрыта или не заполнена.")
    
    report.append(f"\n[Социальный граф]")
    report.append(f"  {'Всего друзей:':<18} {len(friends)}")
    report.append(f"  {'Внутренних связей:':<18} {len(cross_links) // 2}\n")

    if cross_links:
        report.append("--- ВЗАИМОСВЯЗИ (КТО С КЕМ ДРУЖИТ) ---")
        for f1, f2 in cross_links:
            report.append(f"[*] {f1} <---> {f2}")
        report.append("\n")

    report.append("--- ПОЛНЫЙ СПИСОК ДРУЗЕЙ ---")
    for idx, f in enumerate(friends, 1):
        report.append(f"{idx}. {f['name']} ({f['url']})")

    # Сохранение файла
    try:
        with open(filename, "w", encoding="utf-8") as file:
            file.write("\n".join(report))
        console.print(f"[bold green][+][/bold green] Текстовое досье успешно сохранено в: [bold]{filename}[/bold]")
    except Exception as e:
        console.print(f"[bold red][!] Ошибка сохранения файла:[/bold red] {e}")