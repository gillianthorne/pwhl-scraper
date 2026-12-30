from app.scrape_data import get_game_events, get_games, get_players, get_player_data
import app.write_data as wd
from app.utils import format_exception, normalize_string
from app.read_db import get_players_names


# same structure for all tables:
    # 1. get list of data
    # 2. write to database (as many times as needed)
    # 3. if either of those error out, don't break but instead print to console
    # (this will be run in cron with an output being emailed to me nightly, so i will be checking)
def players():
    try:
        [player_list, new_players, moving_players, update_players, current_players] = get_players()
        wd.write_players(player_list)
        wd.write_player_history(moving_players)
        # current players comes after player_history because otherwise we would have duplicates
        wd.write_current_players(new_players)
        wd.update_current_players(update_players)
        wd.delete_current_players(current_players)
    except Exception as e:
        print("Couldn't write players")
        print(e)
        print("stack trace:")
        print(format_exception(e))
        print("occurred on line {}".format(e.__traceback__.tb_lineno))

# i want to update this one to merge the two game dicts i had into one so it isn't an insert-update situation
def games():
    try:
        games_list = get_games()
        wd.write_games(games_list.values())
    except Exception as e:
        print("Couldn't write games")
        print(e)
        print("stack trace:")
        print(format_exception(e))
        print("occurred on line {}".format(e.__traceback__.tb_lineno))

def game_events():
    try:
        game_events_list = get_game_events()
        wd.write_goalie_changes(game_events_list["goalie_changes"])
        wd.write_faceoffs(game_events_list["faceoffs"])
        wd.write_shots(game_events_list["shots"])
        wd.write_goals(game_events_list["goals"])
        wd.write_assists(game_events_list["assists"])
        wd.write_plusminus(game_events_list["plus_minus"])
        wd.write_penalty(game_events_list["penalties"])
        wd.write_hits(game_events_list["hits"])
        wd.write_blocked_shots(game_events_list["blocked_shots"])
        wd.write_shootouts(game_events_list["shootouts"])
        wd.write_penalty_shots(game_events_list["penalty_shots"])
    except Exception as e:
        print("Couldn't write game events")
        print(e)
        print("stack trace:")
        print(format_exception(e))
        print("occurred on line {}".format(e.__traceback__.tb_lineno))

def normalize_players():
    try:
        players_list = get_players_names()
        players_list = [{"player_id": player[0], "name": player[1], "normalized_name": normalize_string(player[1])} for player in players_list]
        print(players_list)
        wd.write_normalized_players(players_list)
    except Exception as e:
        print("Couldn't normalize players")
        print(e)
        print("stack trace:")
        print(format_exception(e))
        print("occurred on line {}".format(e.__traceback__.tb_lineno))

def players_data():
    try:
        time_on_ice_list = get_player_data()
        wd.write_time_on_ice(time_on_ice_list)

    except Exception as e:
        print("Couldn't write player data")
        print(e)
        print("stack trace:")
        print(format_exception(e))
        print("occurred on line {}".format(e.__traceback__.tb_lineno))

if __name__ == "__main__":
    # players()
    # games()
    # game_events()
    # normalize_players()
    players_data()