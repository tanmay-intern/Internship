import getpass
import psycopg


def get_businesses_by_city(city, password):
    """Return businesses in a city using a parameterized query."""

    with psycopg.connect(
        host="127.0.0.1",
        port=5432,
        dbname="day02_db",
        user="postgres",
        password=password,
    ) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT business_id, name, city, industry, website
                FROM business
                WHERE city = %s
                ORDER BY business_id;
                """,
                (city,)
            )
            return cursor.fetchall()


if __name__ == "__main__":
    city_name = input("Enter city name: ").strip()

    if not city_name:
        print("Please enter a city name.")
    else:
        try:
            password = getpass.getpass("PostgreSQL password: ")
            businesses = get_businesses_by_city(city_name, password)

            print(f"\nBusinesses in {city_name}:")
            for business in businesses:
                print(business)

            print(f"\nTotal found: {len(businesses)}")

        except Exception as error:
            print(f"Database error: {error}")
