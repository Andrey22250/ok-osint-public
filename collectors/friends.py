import re
from rich.console import Console

console = Console()

def get_friends(page, profile_url):
    """
    Собирает список друзей, корректно отделяя имена от статусов.
    """
    url = f"{profile_url}/friends"
    console.print(f"[bold cyan][*][/bold cyan] Сбор друзей по адресу: {url}")
    
    page.goto(url, wait_until="domcontentloaded")
    page.wait_for_timeout(1000)

    for i in range(2):
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(750)

    friends =[]
    
    # Сначала находим все карточки друзей целиком
    # Селекторы ОК для карточек: '.user-grid-card' или '.ugrid_i'
    friend_cards = page.locator('.user-grid-card, .ugrid_i').all()

    for card in friend_cards:
        name = ""
        link = ""
        
        try:
            # Ищем ссылку именно на профиль, а не на статус/пост.
            # Ссылки на профиль в ОК выглядят как /profile/123 или /username,
            # но НЕ содержат /feed/, /topic/, /video/, /album/, /photo/ и т.п.
            NON_PROFILE = re.compile(
                r'/(feed|topic|video|album|photo|music|present|dk|group|app)',
                re.IGNORECASE
            )
            profile_link_el = None
            for a in card.locator('a').all():
                href = a.get_attribute('href') or ''
                if href and not NON_PROFILE.search(href):
                    profile_link_el = a
                    link = href
                    break

            if not profile_link_el:
                continue

            # Имя берём из специфичного элемента, а не из всей ссылки
            name_element = card.locator('.user-card_name, .o, [data-l*="User_name"]').first
            if name_element.count() > 0:
                name = name_element.inner_text().strip()
            else:
                full_text = profile_link_el.inner_text().strip()
                name = full_text.split('\n')[0].strip()

        except Exception:
            continue
        
        # --- ФИЛЬТРЫ (остаются без изменений) ---
        if name and link:
            clean_link = link.split('?')[0] 
            
            if '/dk' in clean_link: continue
            if "общ" in name.lower() and "друг" in name.lower(): continue
            if any(word in name.lower() for word in["написать", "позвонить", "подарок", "сообщение"]): continue

            if not clean_link.startswith("http"):
                clean_link = f"https://ok.ru{clean_link}"
                
            friends.append({"name": name, "url": clean_link})

    # Убираем дубликаты
    unique_friends =[]
    seen = set()
    for f in friends:
        if f['url'] not in seen:
            seen.add(f['url'])
            unique_friends.append(f)

    return unique_friends