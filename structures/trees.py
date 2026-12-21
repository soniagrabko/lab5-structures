class Node:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.left = None
        self.right = None


class BinarySearchTree:
    def __init__(self):
        self.root = None

    def insert(self, key, value):
        self.root = self._insert(self.root, key, value)

    def _insert(self, node, key, value):
        if node is None:
            return Node(key, value)
        if key == node.key:
            node.value = value
        elif key < node.key:
            node.left = self._insert(node.left, key, value)
        else:
            node.right = self._insert(node.right, key, value)
        return node


    def search(self, key):
        return self._search(self.root, key)

    def _search(self, node, key):
        if node is None:
            raise KeyError(key)
        if key < node.key:
            return self._search(node.left, key)
        if key > node.key:
            return self._search(node.right, key)
        return node.value

  
    def find_min(self):
        if self.root is None:
            raise ValueError("Дерево порожнє")
        node = self._min_node(self.root)
        return node.key, node.value

    def _min_node(self, node):
        if node.left is None:
            return node
        return self._min_node(node.left)

    def find_max(self):
        if self.root is None:
            raise ValueError("Дерево порожнє")
        node = self._max_node(self.root)
        return node.key, node.value

    def _max_node(self, node):
        if node.right is None:
            return node
        return self._max_node(node.right)


    def inorder_traversal(self):
        yield from self._inorder(self.root)

    def _inorder(self, node):
        if node is None:
            return
        yield from self._inorder(node.left)
        yield (node.key, node.value)
        yield from self._inorder(node.right)


    def get_height(self):
        return self._height(self.root)

    def _height(self, node):
        if node is None:
            return 0
        return 1 + max(self._height(node.left), self._height(node.right))

    def find_range(self, min_key, max_key):
        result = []
        self._find_range(self.root, min_key, max_key, result)
        return result

    def _find_range(self, node, min_key, max_key, result):
        if node is None:
            return
        
        if min_key < node.key:
            self._find_range(node.left, min_key, max_key, result)
        if min_key <= node.key <= max_key:
            result.append((node.key, node.value))
       
        if node.key < max_key:
            self._find_range(node.right, min_key, max_key, result)

   
    def delete(self, key):
        self.root = self._delete(self.root, key)

    def _delete(self, node, key):
        if node is None:
            raise KeyError(key)

        if key < node.key:
            node.left = self._delete(node.left, key)
            return node
        if key > node.key:
            node.right = self._delete(node.right, key)
            return node

        
        if node.left is None:
            return node.right
        if node.right is None:
            return node.left

       
        y = node.right
        if y.left is None:
            node.key, node.value = y.key, y.value
            node.right = y.right
        else:
            parent = y
            z = y.left
            while z.left is not None:
                parent = z
                z = z.left
            node.key, node.value = z.key, z.value
            parent.left = z.right
        return node

    def is_valid_bst(self):
        return self._is_valid(self.root, None, None)

    def _is_valid(self, node, low, high):
        if node is None:
            return True
        if low is not None and node.key <= low:
            return False
        if high is not None and node.key >= high:
            return False
        return (self._is_valid(node.left, low, node.key) and
                self._is_valid(node.right, node.key, high))


class BSTIterator:
    def __init__(self, root):
        self._stack = []
        self._push_left(root)

    def _push_left(self, node):
        while node is not None:
            self._stack.append(node)
            node = node.left

    def hasNext(self):
        return len(self._stack) > 0

    def next(self):
        if not self._stack:
            raise StopIteration
        node = self._stack.pop()
        self._push_left(node.right)
        return (node.key, node.value)


