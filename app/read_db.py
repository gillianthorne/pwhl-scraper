import app.db as db
import app.config as config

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
        cursor.execute("SELECT id, team_id FROM current_players")
        result = cursor.fetchall()
        cursor.close()

        # using a dict instead of a list because we need to map the player id to their team id
        current_players = {}
        for player in result:
            current_players[str(player[0])] = player[1]
        return current_players
    except Exception as err:
        print(f"Error in function get_current_players(): {err}")
        cursor.close()
        return -1

def get_players_names():
    conn = db.get_connection()
    cursor = db.get_cursor(conn)

    try:
        cursor.execute("SELECT id, name FROM players")
        result = cursor.fetchall()
        cursor.close()
        players = []
        for player in result:
            players.append(player)
        return players
    except Exception as err:
        print(f"Error in function get_players(): {err}")
        cursor.close()
        return -1

def get_season_year():
    conn = db.get_connection()
    cursor = db.get_cursor(conn)

    try:
        cursor.execute("SELECT season_year FROM seasons WHERE id = %s", (config.SEASON,))
        result = cursor.fetchone()
        cursor.close()
        return result[0]
    except Exception as err:
        print(f"Error in function get_season_year(): {err}")
        cursor.close()
        return -1
