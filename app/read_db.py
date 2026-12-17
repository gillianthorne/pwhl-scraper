import app.db as db

def get_table_max(table_name):
    conn = db.get_connection()
    cursor = db.get_cursor(conn)

    try:
        cursor.execute("SELECT MAX(id) FROM %s", table_name)
        result = cursor.fetchone()
        cursor.close()
        return result
    except Exception as err:
        print(f"Error: {err}")
        cursor.close()
        return -1

def get_row_count(table_name):
    conn = db.get_connection()
    cursor = db.get_cursor(conn)

    try:
        cursor.execute("SELECT COUNT(*) FROM %s", table_name)
        result = cursor.fetchall()
        cursor.close()
        return result
    except Exception as err:
        print(f"Error in function get_row_count(): {err}")
        cursor.close()
        return -1

def get_venues():
    conn = db.get_connection()
    cursor = db.get_cursor(conn)

    try:
        cursor.execute("SELECT venue_id, name FROM arenas")
        result = cursor.fetchall()
        cursor.close()
        venues = {}
        for venue in result:
            venues[venue[1]] = venue[0]
        return venues
    except Exception as err:
        print(f"Error in function get_venues(): {err}")
        return -1

def get_teams():
    conn = db.get_connection()
    cursor = db.get_cursor(conn)

    try:
        cursor.execute("SELECT id, name FROM teams")
        result = cursor.fetchall()
        cursor.close()
        teams = {}
        for team in result:
            teams[team[1]] = team[0]
        return teams
    except Exception as err:
        print(f"Error in function get_teams(): {err}")
        cursor.close()
        return -1

def get_current_players():
    conn = db.get_connection()
    cursor = db.get_cursor(conn)

    try:
        cursor.execute("SELECT id FROM current_players")
        result = cursor.fetchall()
        cursor.close()
        current_players = set()
        for player in result:
            current_players.add(player[0])
        return current_players
    except Exception as err:
        print(f"Error in function get_current_players(): {err}")
        cursor.close()
        return -1