"""Challenge 1 · Know the database.

Run:  python -m challenges.challenge1_explore
When you have the answers, write them in answers.json.
"""
from lib.connection import query


def main() -> None:
    # Starting point: which tables exist.
    print(query("select table_name from information_schema.tables where table_schema = 'public'"))
    # TODO: explore. query("select ...") gives you a polars DataFrame.
    print(query("select count(*) from users ")) # CANTIDAD DE USUARIOS
    print(query("select plan, COUNT(*) AS total from users GROUP BY plan ORDER BY total DESC"))
    print(query("select ts from events GROUP BY ts ORDER BY ts ASC"))

    
if __name__ == "__main__":
    main()
