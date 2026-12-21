import json
from datetime import datetime
from pathlib import Path

_DELETED = object()
LOG_FILE = Path("history.log")


def log_insert(key):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] Додано елемент: Ключ={key}\n")

class MyHashTable:
    def __init__(self, capacity = 11):
        self.capacity = capacity
        self.size = 0
        self.table = [None] * capacity
    def _hash1(self, key):
        return hash(key) % self.capacity
    def _hash2(self, key):
        return 1 + (hash(key) % (self.capacity - 1))
    
    def _rehash(self):
        filled_cells = []
        for cell in self.table:
            if cell is not None and cell is not _DELETED:
                filled_cells.append(cell)
        
        new_capacity = self.capacity * 2
        while True:
            is_prime = True
            if new_capacity < 2:
                is_prime = False
            else:
                for d in range(2, new_capacity):
                    if new_capacity % d == 0:
                        is_prime = False
                        break
            if is_prime:
                break

            new_capacity += 1

        self.capacity = new_capacity
        self.size = 0
        self.table = [None] * self.capacity

        for cell in filled_cells:
            self.put(cell[0], cell[1], log=False)


    def cell_finder(self, key):
        i = 0
        h1 = self._hash1(key)
        h2 = self._hash2(key)
        first_deleted = None

        while True:
            index = (h1 + i * h2) % self.capacity
            cell = self.table[index]

            if cell is None:
                if first_deleted is not None:
                    return first_deleted
                return index

            if cell is _DELETED:
                if first_deleted is None:
                    first_deleted = index
            elif cell[0] == key:  
                return index

            i += 1

    def put (self, key, value, log=True):
        index = self.cell_finder(key)

        if self.table[index] is None or self.table[index] is _DELETED:
            if (self.size + 1) / self.capacity > 0.7:
                self._rehash()

            index = self.cell_finder(key)
            self.table[index] = (key, value)
            self.size += 1
        else:
            self.table[index] = (key, value)
        if log:
            log_insert(key)
        

    def get (self, key):
        index = self.cell_finder(key)
        cell = self.table[index]

        if cell is None or cell is _DELETED:
            raise KeyError(key)
        
        return cell[1]
    
    def __getitem__(self, key):
        return self.get(key)
    
    def __setitem__(self, key, value):
        self.put(key, value)
        
    def __len__(self):
        return self.size

    def __delitem__(self, key):
        index = self.cell_finder(key)
        cell = self.table[index]
        if cell is None or cell is _DELETED:
            raise KeyError(key)
        else:
            self.table[index] = _DELETED
            self.size -= 1
    
    def __iter__(self):
        for cell in self.table:
            if cell is not None and cell is not _DELETED:
                yield cell[0]

    def items(self):
        for cell in self.table:
            if cell is not None and cell is not _DELETED:
                yield (cell[0], cell[1])
    

    def save_to_json(self, file_path):
        path = Path(file_path)
        data = []
        for k, v in self.items():
            data.append({"key": k, "value": v})
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def load_from_json(self, file_path):
        path = Path(file_path)
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            raise FileNotFoundError(f"Файл {path} не знайдено")
        except json.JSONDecodeError:
            raise ValueError(f"Файл {path} пошкоджений: некоректний JSON")

        if not isinstance(data, list):
            raise ValueError(f"Файл {path} пошкоджений: очікувався список")
        for item in data:
            if not isinstance(item, dict) or "key" not in item or "value" not in item:
                raise ValueError(f"Файл {path} пошкоджений: невірний запис {item}")

        self.__init__()
        for item in data:
            self.put(item["key"], item["value"], log=False)
    