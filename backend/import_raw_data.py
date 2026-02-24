import psycopg
import os

db_params: dict = {
    "host": "database",
    "dbname": "postgres",
    "user": "postgres",
    "password": "postgres",
    "autocommit": False
}

directory = './raw_data'
files = sorted([f for f in os.listdir(directory) if f.endswith('.csv')])
batch_size = 100

# Track the current file globally so the error handler can see it
current_file = ""

try:
    with psycopg.connect(**db_params) as conn:
        with conn.cursor() as cur:
            for i, filename in enumerate(files, 1):
                current_file = filename  # Update tracker
                file_path = os.path.join(directory, filename)
                
                with open(file_path, "r", encoding="latin-1") as f:
                    # Using NULL '' to handle empty numeric fields
                    with cur.copy("COPY weather_staging FROM STDIN WITH (FORMAT CSV, HEADER, NULL '')") as copy:
                        while data := f.read(8192):
                            copy.write(data)
                
                # Commit every 100 files
                if i % batch_size == 0:
                    conn.commit()
                    print(f"Committed up to file {i}: {filename}")

            # Final commit for remaining files
            conn.commit()
            print("Successfully imported all weather data.")

except Exception as e:
    print("\n" + "!" * 40)
    print(f"SCRIPT FAILED ON FILE: {current_file}")
    print(f"ERROR: {e}")
    print("!" * 40)
    # Re-raise the error to ensure the script exits with a non-zero status
    raise