from datetime import datetime
from rich.console import Console
from rich.theme import Theme

console = Console(theme=Theme({
    "success": "bold green",
    "info": "bold yellow",
    "error": "bold red",
}))

# Імпорт пакета
try:
    from structures import MyHashTable, BSTree, BSTIterator
    console.print("[OK] Модулі structures успішно імпортовано", style="success")
except ImportError as e:
    console.print(f"[ERROR] Помилка імпорту: {e}", style="error")
    raise SystemExit(1)


def fmt(ts):
    return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M")


def demo_hashtable():
    table = MyHashTable()
    console.print("[OK] Створено екземпляр MyHashTable", style="success")

    console.print("[INFO] Тестування додавання елементів", style="info")
    table["apple"] = 10
    table["banana"] = 20
    table["cherry"] = 30
    console.print(f"apple = {table['apple']}, кількість елементів: {len(table)}")

    console.print("[INFO] Тестування оновлення значення", style="info")
    table["apple"] = 100
    console.print(f"apple = {table['apple']}")

    console.print("[INFO] Тестування видалення", style="info")
    del table["banana"]
    console.print(f"Ключі після видалення: {list(table)}")

    console.print("[INFO] Тестування пошуку відсутнього ключа", style="info")
    try:
        table["banana"]
    except KeyError as e:
        console.print(f"[ERROR] Ключ {e} не знайдено", style="error")

    console.print("[INFO] Тестування розширення таблиці (rehash)", style="info")
    fruits = ["date", "elderberry", "fig", "grape", "honeydew", "kiwi"]
    for i, fruit in enumerate(fruits):
        table[fruit] = (i + 4) * 10
    console.print(f"Місткість: {table.capacity}, елементів: {len(table)}")
    return table

def demo_persistence(table, filename="hashtable.json"):
    console.print(f"[INFO] Початок збереження хеш-таблиці у {filename}", style="info")
    try:
        table.save_to_json(filename)
        console.print(f"[OK] Таблицю збережено у {filename}", style="success")
    except OSError as e:
        console.print(f"[ERROR] Не вдалося зберегти файл: {e}", style="error")
        return

    console.print(f"[INFO] Початок завантаження таблиці з {filename}", style="info")
    loaded = MyHashTable()
    try:
        loaded.load_from_json(filename)
        console.print(f"[OK] Завантажено {len(loaded)} елементів", style="success")
        console.print(f"Відновлені дані: {dict(loaded.items())}")
    except (FileNotFoundError, ValueError) as e:
        console.print(f"[ERROR] {e}", style="error")

    console.print("[INFO] Тестування завантаження відсутнього файлу", style="info")
    try:
        MyHashTable().load_from_json("no_such_file.json")
    except FileNotFoundError as e:
        console.print(f"[ERROR] {e}", style="error")

    console.print("[INFO] Тестування завантаження пошкодженого файлу", style="info")
    with open("broken.json", "w", encoding="utf-8") as f:
        f.write('[{"key": "apple", "value": ')
    try:
        MyHashTable().load_from_json("broken.json")
    except ValueError as e:
        console.print(f"[ERROR] {e}", style="error")

def demo_tree():
    test_data = [
        (datetime(2023, 10, 5, 14, 20), {"amount": 500, "desc": "Оплата кафе"}),
        (datetime(2023, 10, 1, 0, 5), {"amount": 150, "desc": "Netflix Subscription"}),
        (datetime(2023, 10, 10, 9, 0), {"amount": 12000, "desc": "Зарплата"}),
        (datetime(2023, 10, 3, 18, 45), {"amount": 800, "desc": "Продукти (Сільпо)"}),
        (datetime(2023, 10, 8, 12, 30), {"amount": 2100, "desc": "Комунальні платежі"}),
        (datetime(2023, 10, 2, 11, 15), {"amount": 300, "desc": "Таксі"}),
        (datetime(2023, 10, 9, 21, 0), {"amount": 450, "desc": "Аптека"}),
        (datetime(2023, 10, 6, 17, 10), {"amount": 1200, "desc": "Бензин"}),
    ]

    registry = BSTree()
    console.print("[OK] Створено екземпляр BSTree", style="success")

    console.print("[INFO] Тестування методу insert()", style="info")
    for dt, info in test_data:
        registry.insert(dt.timestamp(), info)
        console.print(f"Додано: {dt.strftime('%Y-%m-%d %H:%M')} | {info['desc']}")

    console.print("[INFO] Тестування методу inorder_traversal() (хронологічний аудит)", style="info")
    for ts, info in registry.inorder_traversal():
        console.print(f"{fmt(ts)}  {info['desc']}: {info['amount']}")

    console.print("[INFO] Тестування методів find_min() і find_max()", style="info")
    min_ts, min_info = registry.find_min()
    max_ts, max_info = registry.find_max()
    console.print(f"Найперша подія: {fmt(min_ts)} ({min_info['desc']})")
    console.print(f"Остання подія: {fmt(max_ts)} ({max_info['desc']})")

    console.print("[INFO] Тестування методу search()", style="info")
    console.print(f"Знайдено: {registry.search(test_data[5][0].timestamp())}")
    try:
        registry.search(0)
    except KeyError:
        console.print("[ERROR] Транзакцію з ключем 0 не знайдено", style="error")

    console.print("[INFO] Тестування методу find_range() (з 4 по 7 жовтня)", style="info")
    start = datetime(2023, 10, 4, 0, 0).timestamp()
    end = datetime(2023, 10, 7, 23, 59).timestamp()
    for ts, info in registry.find_range(start, end):
        console.print(f"В діапазоні: {fmt(ts)} -> {info['desc']}")

    console.print("[INFO] Тестування методу delete()", style="info")
    console.print(f"Висота до видалення: {registry.get_height()}")
    registry.delete(test_data[4][0].timestamp())
    console.print(f"Транзакцію за 8 жовтня видалено. Нова висота: {registry.get_height()}")
    try:
        registry.delete(test_data[4][0].timestamp())
    except KeyError:
        console.print("[ERROR] Повторне видалення: транзакцію вже не знайдено", style="error")

    console.print("[INFO] Тестування методу is_valid_bst()", style="info")
    if registry.is_valid_bst():
        console.print("[OK] Дерево відповідає властивостям BST", style="success")
    else:
        console.print("[ERROR] Порушено структуру дерева пошуку", style="error")

    console.print("[INFO] Тестування BSTIterator", style="info")
    iterator = BSTIterator(registry.root)
    for _ in range(2):
        ts, info = iterator.next()
        console.print(f"next(): {fmt(ts)} {info['desc']}")
    console.print(f"hasNext(): {iterator.hasNext()}")
    return registry


def save_results(table, tree, filename="results.txt"):
    console.print(f"[INFO] Початок запису у файл {filename}", style="info")
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"HashTable: {dict(table.items())}\n")
            f.write("BSTree (хронологічно):\n")
            for ts, info in tree.inorder_traversal():
                f.write(f"  {fmt(ts)}  {info['desc']}: {info['amount']}\n")
        console.print(f"[OK] Дані записано у {filename}", style="success")
    except OSError as e:
        console.print(f"[ERROR] Помилка запису у файл: {e}", style="error")


if __name__ == "__main__":
    t = demo_hashtable()
    demo_persistence(t)
    b = demo_tree()
    save_results(t, b)