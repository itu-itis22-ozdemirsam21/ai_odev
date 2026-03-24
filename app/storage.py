import os
import string


class FlatStorage:
    def __init__(self, base_dir="data/storage"):
        self.base_dir = base_dir
        os.makedirs(self.base_dir, exist_ok=True)
        self._ensure_files()

    def _ensure_files(self):
        for letter in string.ascii_lowercase:
            path = os.path.join(self.base_dir, "{0}.data".format(letter))
            if not os.path.exists(path):
                with open(path, "w", encoding="utf-8"):
                    pass

    def _get_file_path(self, token):
        token = (token or "").strip().lower()
        if not token:
            return os.path.join(self.base_dir, "z.data")

        first = token[0]
        if first not in string.ascii_lowercase:
            first = "z"

        return os.path.join(self.base_dir, "{0}.data".format(first))

    def add_index_entry(self, token, relevant_url, origin_url, depth, score):
        path = self._get_file_path(token)
        line = "{0} {1} {2} {3} {4}\n".format(
            token,
            relevant_url,
            origin_url,
            depth,
            score,
        )
        with open(path, "a", encoding="utf-8") as f:
            f.write(line)

    def read_file(self, letter):
        letter = letter.lower()
        path = os.path.join(self.base_dir, "{0}.data".format(letter))
        if not os.path.exists(path):
            return []

        with open(path, "r", encoding="utf-8") as f:
            return [line.rstrip("\n") for line in f]

    def clear_all(self):
        for letter in string.ascii_lowercase:
            path = os.path.join(self.base_dir, "{0}.data".format(letter))
            with open(path, "w", encoding="utf-8"):
                pass
        
        visited_path = os.path.join(self.base_dir, "visited.txt")
        if os.path.exists(visited_path):
            os.remove(visited_path)

    def load_visited(self) -> set:
        visited = set()
        path = os.path.join(self.base_dir, "visited.txt")
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    visited.add(line.strip())
        return visited

    def add_visited(self, url: str) -> None:
        path = os.path.join(self.base_dir, "visited.txt")
        with open(path, "a", encoding="utf-8") as f:
            f.write(url + "\n")