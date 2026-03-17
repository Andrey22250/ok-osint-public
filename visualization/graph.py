from pyvis.network import Network
from rich.console import Console

console = Console()

def build_html_graph(target_name, target_friends, cross_links):
    """
    Строит интерактивный граф связей
    cross_links - список кортежей с пересечениями (ИмяДруга1, ИмяДруга2)
    """
    console.print("\n[bold yellow][*][/bold yellow] Генерация интерактивного графа...")
    
    net = Network(height="800px", width="100%", bgcolor="#1a1a1a", font_color="white")
    net.barnes_hut(gravity=-8000) # Настройки физики, чтобы граф "дышал"

    # Добавляем центральную цель (красный узел, побольше)
    net.add_node(target_name, label=target_name, color="#ff4a32", size=30)

    # Добавляем друзей первого круга (синие узлы)
    for f in target_friends:
        net.add_node(f['name'], label=f['name'], color="#00a8e8", size=15)
        # Связываем цель с другом
        net.add_edge(target_name, f['name'], color="#B300A7")

    # Добавляем связи МЕЖДУ друзьями (зеленые линии)
    added_links = 0
    for node1, node2 in cross_links:
        try:
            net.add_edge(node1, node2, color="#00ff00")
            added_links += 1
        except Exception:
            pass # Если узел почему-то не найден

    filename = "osint_report_graph.html"
    net.save_graph(filename)
    console.print(f"[bold green][+][/bold green] Граф сохранен в файл: {filename}")
    console.print(f"    Найдено перекрестных связей: {added_links}")