import re
from rich.console import Console

console = Console()

def get_profile_info(page, target_id):
    profile_data = {
        "id": target_id,
        "url": f"https://ok.ru/profile/{target_id}",
        "name": "Неизвестно",
        "about":[],
        "stats": {
            "subscribers": "0",
            "online": "Нет",
            "last_visit": "Неизвестно",
            "device": ""
        },
        "privacy": {
            "is_closed": "Нет",
            "is_verified": "Нет",
            "hidden_from_search": "Нет (или неизвестно)"
        }
    }

    console.print(f"\n[bold cyan][*][/bold cyan] Переходим в профиль: {profile_data['url']}")
    page.goto(profile_data['url'], wait_until="domcontentloaded")
    page.wait_for_timeout(1500)

    # --- 1. СБОР БАЗОВЫХ ДАННЫХ И ПРИВАТНОСТИ ---
    try:
        name_element = page.locator("h1").first
        if name_element.is_visible():
            profile_data["name"] = name_element.inner_text().strip()
            console.print(f"[bold green][+][/bold green] Имя: {profile_data['name']}")

        if page.locator('text="Закрытый профиль"').count() > 0 or page.locator('.tip-block_lock').count() > 0:
            profile_data["privacy"]["is_closed"] = "Да"
            console.print("[bold red][!] Профиль закрыт настройками приватности.[/bold red]")

        if page.locator('[title="Официальная страница"]').count() > 0 or page.locator('.official-page_ic').count() > 0:
            profile_data["privacy"]["is_verified"] = "Да"

        status_texts = page.locator('.profile-user-info, .mctc_info, .online-status').all_inner_texts()
        for text in status_texts:
            text_lower = text.lower()
            if "на сайте" in text_lower or "онлайн" in text_lower:
                profile_data["stats"]["online"] = "Да"
                profile_data["stats"]["last_visit"] = "Сейчас"
                break
            elif "заходил" in text_lower or "был" in text_lower:
                match = re.search(r'(заходил.*?|был.*?)(\n|$)', text_lower)
                if match:
                    profile_data["stats"]["last_visit"] = match.group(1).strip().capitalize()
                break

        if page.locator('.ic_mobile').count() > 0 or page.locator('[data-l="t, mobile"]').count() > 0:
            profile_data["stats"]["device"] = "[Mobile]"

    except Exception as e:
        console.print(f"[dim]Ошибка при сборе метаданных: {e}[/dim]")


    # --- 2. СБОР ИНФОРМАЦИИ "О СЕБЕ" ---
    about_url = f"{profile_data['url']}/about"
    console.print("[bold yellow][*][/bold yellow] Собираем информацию (вкладка 'О себе')...")
    page.goto(about_url, wait_until="domcontentloaded")
    page.wait_for_timeout(1500)

    try:
        selectors =['#hook_Block_UserProfileAboutTop', '#hook_Block_UserProfileDetails', '[data-block="AboutUser"]', '.user-profile-info', '#hook_Block_MiddleColumn']
        raw_text_blocks =[]
        for selector in selectors:
            elements = page.locator(selector).all()
            if elements:
                for el in elements:
                    if el.is_visible(): raw_text_blocks.append(el.inner_text())
                break 

        # ДОБАВЛЕНЫ ЗАГОЛОВКИ ПРО РОДСТВЕННИКОВ В СТОП-СЛОВА
        stop_words =[
            "редактировать", "добавить", "о себе", "подробная информация", 
            "подробная информация о профиле", "друзья", "фото", "группы", "игры", 
            "заметки", "подарки", "ещё", "написать сообщение", "перевести деньги", 
            "сделать подарок", "подписаться", "учеба", "личное", "контакты", "лента",
            "родственники", "братья, сестры", "дети", "родители"
        ]
        
        cleaned_lines =[]
        for text in raw_text_blocks:
            lines =[line.strip() for line in text.split('\n') if line.strip()]
            for line in lines:
                line = re.sub(r'([a-zа-яё])([A-ZА-ЯЁ])', r'\1 \2', line)
                line = re.sub(r'([a-zA-Zа-яА-ЯёЁ])(\d)', r'\1 \2', line)
                line = re.sub(r'(\d)([a-zA-Zа-яА-ЯёЁ])', r'\1 \2', line)
                # Убираем неразрывные пробелы
                line = line.replace('\xa0', ' ')
                
                line_lower = line.lower()

                if "подписчик" in line_lower:
                    nums = re.findall(r'\d+', line)
                    if nums: profile_data["stats"]["subscribers"] = "".join(nums)
                    continue

                if len(line) > 2 and line_lower not in stop_words and line != profile_data["name"]:
                    cleaned_lines.append(line)

        # СЛОВАРЬ СТЕПЕНЕЙ РОДСТВА ДЛЯ ПРОВЕРКИ
        relatives_keywords = {
            "мама", "папа", "брат", "сестра", "бабушка", "дедушка", 
            "сын", "дочь", "дядя", "тетя", "тётя", "племянник", 
            "племянница", "внук", "внучка", "муж", "жена", "мать", "отец"
        }

        facts = set()
        i = 0
        while i < len(cleaned_lines):
            current_line = cleaned_lines[i]
            lower_current = current_line.lower()

            # 1. Склеивание: Учеба и работа
            if lower_current.startswith("окончил") or lower_current.startswith("учился"):
                if i + 1 < len(cleaned_lines) and not cleaned_lines[i+1].lower().startswith("окончил"):
                    current_line += f": {cleaned_lines[i+1]}"
                    i += 1
                    if i + 1 < len(cleaned_lines) and cleaned_lines[i+1].lower().startswith("с "):
                        current_line += f" ({cleaned_lines[i+1]})"
                        i += 1
                        
            # 2. Склеивание: РОДСТВЕННИКИ
            # Проверяем, является ли следующая строка статусом родства
            elif i + 1 < len(cleaned_lines) and cleaned_lines[i+1].lower() in relatives_keywords:
                relation = cleaned_lines[i+1].lower()
                current_line = f"Родственник: {current_line} ({relation})"
                i += 1 # Пропускаем следующую строку, так как мы её уже забрали
                
            # 3. Склеивание: Семейное положение
            elif lower_current in["в браке с", "встречается с", "помолвлен с", "помолвлена с"]:
                 if i + 1 < len(cleaned_lines):
                    current_line = f"Семейное положение: {current_line} {cleaned_lines[i+1]}"
                    i += 1

            if current_line not in facts:
                facts.add(current_line)
                profile_data["about"].append(current_line)
            i += 1
            
        console.print(f"[bold green][+][/bold green] Найдено фактов о пользователе: {len(profile_data['about'])}")

    except Exception:
         pass

    return profile_data