from app.storage import FlatStorage


def main():
    storage = FlatStorage()
    storage.clear_all()

    storage.add_index_entry(
        "python",
        "https://example.com/python",
        "https://example.com/",
        1,
        4,
    )
    storage.add_index_entry(
        "crawler",
        "https://example.com/about",
        "https://example.com/",
        2,
        1,
    )
    storage.add_index_entry(
        "search",
        "https://example.com/search",
        "https://example.com/",
        1,
        3,
    )
    storage.add_index_entry(
        "zebra",
        "https://example.com/zebra",
        "https://example.com/",
        2,
        2,
    )

    print("p.data:", storage.read_file("p"))
    print("c.data:", storage.read_file("c"))
    print("s.data:", storage.read_file("s"))
    print("z.data:", storage.read_file("z"))


if __name__ == "__main__":
    main()