from sqlalchemy import text

from src.utils.db import get_engine


SQL_PATH = "sql/create_analytics_views.sql"


def main():
    engine = get_engine()

    with open(SQL_PATH, "r") as file:
        sql_script = file.read()

    with engine.begin() as connection:
        connection.execute(text(sql_script))

    print("Analytics views created successfully.")


if __name__ == "__main__":
    main()