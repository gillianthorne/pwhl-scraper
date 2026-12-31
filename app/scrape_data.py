import mysql
import requests
import json
import datetime
import math
import app.config as config
import app.utils as utils
import app.read_db as rd

def return_json(url):
    # since this is literally just json, no need for beautifulsoup. just requests.get and go
    response = requests.get(url)
    # okay it isn't parsed as json: it's stored in round brackets. this strips it of them.
    data = response.text[1:-1]
    # and make it a dict for us to use!
    # using try/catch because some game data returns an empty page which errors out
    try:
        data = json.loads(data)
    except Exception as err:
        print(err)
        print(url)
    return data


def get_players():
    # set up empty lists for us to put our data in temporarily
    players = []
    new_players = []
    moving_players = []
    update_players = []

    teams = rd.get_teams()
    print(teams)

    current_players = rd.get_current_players()
    print(current_players)


    # we're counting through each team, with +1 because python goes up to but not including the second number
    for i in range(1, config.MAX_TEAM_ID + 1):
        # this is the ugly ugly url that we're getting data from
        url = f"https://lscluster.hockeytech.com/feed/index.php?feed=statviewfeed&view=roster&team_id={i}&season_id={config.SEASON}&key=446521baf8c38984&client_code=pwhl&site_id=0&league_id=1&lang=en"
        
        roster = return_json(url)

        team = roster["teamName"]

        # replace the accent in montreal so it matches the team name in the database
        if team == "Montréal Victoire":
            team = "Montreal Victoire"

        print(team)

        if team not in teams:
            print(f"Team {team} not found in database. This is likely due to expansion teams skipping numbers. Skipping.")
            continue
        team_id = teams[team]

        # the path to the actual data is janky, but this is it
        for section in roster["roster"][0]["sections"]:
            # if the section we're looking at is actually a hockey player (IDK why it would be)
            if section["title"] in ["Forwards", "Defenders", "Goalies"]:
                for player in section["data"]:

                    if player["row"]["position"] in ["RW", "LW", "C", "F"]:
                        players.append({
                            "player_id": player["row"]["player_id"],
                            "jersey_number": player["row"]["tp_jersey_number"],
                            "name": player["row"]["name"],
                            "position": "F",
                            "shoots": player["row"]["shoots"],
                            "catches": None,
                            "birthdate": player["row"]["birthdate"],
                            "hometown": player["row"]["hometown"],
                            "team_id": team_id
                        })
                    elif player["row"]["position"] in ["RD", "LD", "D"]:
                        players.append({
                            "player_id": player["row"]["player_id"],
                            "jersey_number": player["row"]["tp_jersey_number"],
                            "name": player["row"]["name"],
                            "position": "D",
                            "shoots": player["row"]["shoots"],
                            "catches": None,
                            "birthdate": player["row"]["birthdate"],
                            "hometown": player["row"]["hometown"],
                            "team_id": team_id
                        })
                    elif player["row"]["position"] == "G":
                        players.append({
                            "player_id": player["row"]["player_id"],
                            "jersey_number": player["row"]["tp_jersey_number"],
                            "name": player["row"]["name"],
                            "position": "D",
                            "shoots": None,
                            "catches": player["row"]["catches"],
                            "birthdate": player["row"]["birthdate"],
                            "hometown": player["row"]["hometown"],
                            "team_id": team_id
                        })
                    else:
                        print(f"Unknown position for player {player['row']['name']}: {player['row']['position']}")

                    # check if player is in current_players table, if not add them to it. with start_date of datetime.now() and end_date of None. 
                    # if they are already in current_players on another team, update their end_date to datetime.now() and then add that row to player_history
                    # and then add them to current_players with the new team_id and start_date of datetime.now() and end_date of None

                    # this will break if the server goes down or the script breaks but i'll fix that when that happens. 

                    if player["row"]["player_id"] not in current_players.keys():
                        print(f"Player {player['row']['name']} not found in current_players. Adding them.")

                        new_players.append({
                            "player_id": player["row"]["player_id"],
                            "start_date": datetime.datetime.now().strftime("%Y-%m-%d"),
                            "end_date": None,
                            "team_id": team_id,
                            "jersey_number": player["row"]["tp_jersey_number"],
                            "position": player["row"]["position"],
                        })

                    else:
                        # if the player is in current_players but on a different team, we need to update their end_date and add them to player_history
                        if player["row"]["player_id"] in current_players and current_players[player["row"]["player_id"]] != team_id:
                            print(f"Player {player['row']['name']} has moved from team {current_players[player['row']['player_id']]} to team {team_id}. Updating their current_players and player_history.")

                            moving_players.append({
                                "player_id": player["row"]["player_id"],
                                "start_date": datetime.datetime.now().strftime("%Y-%m-%d"),
                                "end_date": None,
                                "team_id": team_id,
                                "jersey_number": player["row"]["tp_jersey_number"],
                                "position": player["row"]["position"],
                            })
                    # otherwise, we update end_date todatetime.now() for the player in current_players
                        else:
                            print(f"Player {player['row']['name']} is already on team {team_id}. Setting their end_date to now.")
                            update_players.append({
                                "player_id": player["row"]["player_id"],
                                "end_date": datetime.datetime.now().strftime("%Y-%m-%d")
                            })
                    # remove the player from current_players so we can check if there are any players left in current_players that are no longer on the team
                    if player["row"]["player_id"] in current_players:
                        del current_players[player["row"]["player_id"]]

    # return the list of players as well as the remaining players in current_players that are no longer on the team

    return [players, new_players, moving_players, update_players, current_players]

def get_games():
    # set up empty dict for us to put our data in
    games = {}

    season_year = rd.get_season_year()

    try:
        url = f"https://lscluster.hockeytech.com/feed/index.php?feed=statviewfeed&view=schedule&team=-1&season={config.SEASON}&month=-1&location=homeaway&key=694cfeed58c932ee&client_code=pwhl&site_id=2&league_id=1&division_id=-1&lang=en"

        game_list = return_json(url)

        # we'll need venue data later
        venues = rd.get_venues()

        # if you look at what was returned, we want the data specifically in [sections][0][data]
        for game in game_list[0]["sections"][0]["data"]:
            # format the date properly
            # date_str = game["row"]["date_with_day"]

            # formate the game status properly
            win_type = game["row"]["game_status"].split()[-1]

            # if win_type = "Final" turn it into "REG" for regulation
            if win_type == "Final":
                win_type = "REG"
            # otherwise, if win_type is not in ["OT", "SO"] turn it into None (this is for games that haven't been played yet, they'll otherwise default to "EST" because that's my time zone)
            elif win_type not in ["OT", "SO"]:
                win_type = None
            
            date_str = game["row"]["date_with_day"]

            if game["row"]["home_goal_count"] == "-":
                home_goals = 0
                visiting_goals = 0
            else:
                home_goals = game["row"]["home_goal_count"]
                visiting_goals = game["row"]["visiting_goal_count"]

            venue = game["row"]["venue_name"].split("|")[0].strip()

            venue_id = venues.get(venue, 0)  # Default to 0 if venue not found

            # figure out if the game is on or after january 1st
            date = utils.parse_date(date_str, "1900")  # Use a placeholder year for now
            if date[5:7] in ["01", "02", "03", "04", "05", "06"]:
                year = season_year[4:8]
            else:
                year = season_year[0:4]

            date = utils.parse_date(date_str, year)

            

            games[game["row"]["game_id"]] = {
                "game_id": game["row"]["game_id"],
                "home_team": game["prop"]["home_team_city"]["teamLink"],
                "visiting_team": game["prop"]["visiting_team_city"]["teamLink"],
                "season": config.SEASON,
                "venue": venue_id,
                "attendance": 0,
                "start_time": None,
                "end_time": None,
                "duration": None,
                "home_goals": home_goals,
                "visiting_goals": visiting_goals,
                "win_type": win_type,
                "date": date
            }
        print(f"Successfully retrieved {len(games)} games from the schedule.")

    except TypeError as err:
        print(f"Error: {err}")
        print("This typically is a game not found error, which is expected if the game_id is not valid. This is normal behavior for the scraper.")
    except Exception as err:
        print(f"Error: {err}")
        print("This is an unexpected error. Please check the URL and the data returned.")
        print("URL: ", url)
        print("Game list: ", game_list)

    # we're using another page now for the rest of the data
    for i in range(config.MIN_GAME, config.MAX_GAME + 1):
        # initialize a blank dict, i like this more than creating a large one at the end
        
        try:
            url = f"https://lscluster.hockeytech.com/feed/index.php?feed=statviewfeed&view=gameSummary&game_id={i}&key=694cfeed58c932ee&site_id=2&client_code=pwhl&lang=en&league_id="        
            game = return_json(url)["details"]

            game_id = str(game["id"]).strip()
            print(f"Processing game {game_id}...")

            # initialize games[game_id] if it doesn't exist yet
            


            # check if start_time is am or pm
            if game["startTime"][-6:-4] == "PM":
                start_time = utils.parse_game_time(game["startTime"][:-7], "pm")
            else:
                start_time = utils.parse_game_time(game["startTime"][:-7], "am")


            # check if end_time is am or pm
            if game["endTime"][-6:-4] == "PM":
                end_time = utils.parse_game_time(game["endTime"][:-7], "pm")
            else:
                end_time = utils.parse_game_time(game["endTime"][:-7], "am")

            try:

                # if games[game_id] doesn't exist yet, initialize it with the data we have so far
                games[game_id]["game_id"] = game_id
                # games[game_id]["venue"] = venues[game["venue"].split("|")[0].strip()]
                games[game_id]["attendance"] = game["attendance"]
                games[game_id]["start_time"] = start_time
                games[game_id]["end_time"] = end_time
                games[game_id]["duration"] = utils.parse_duration(game["duration"])

            # sometimes the pwhl skips games or orders them weirdly, this should account for that
            except KeyError as err:
                print(f"Error: Game {err} does not exist. (KeyError)")
            except Exception as err:
                print(f"Error: {err}")
                print("This is an unexpected error. Please check the URL and the data returned.")
                print("URL: ", url)
                print("Game data: ", game)
        # sometimes it'll try to get a game and mistake the error code for a game, this should account for that
        except TypeError as err:
            print(f"Error: Game {err} does not exist. (TypeError)")
        except Exception as err:
            print(f"Error: {err}")
            print("This is an unexpected error. Please check the URL and the data returned.")
            print("URL: ", url)
            print("Game data: ", game)
    return games

def get_game_events():
    # a nice structured dict to return all game data
    # then in write_data i can separate each event
    events = {
        "goalie_changes": [],
        "faceoffs": [],
        "shots": [],
        "goals": [],
        "assists": [],
        "plus_minus": [],
        "penalties": [],
        "hits": [],
        "blocked_shots": [],
        "shootouts": [],
        "penalty_shots": []
    }

    for i in range(config.MIN_GAME, config.MAX_GAME):
        try:
            url = f"https://lscluster.hockeytech.com/feed/index.php?feed=statviewfeed&view=gameCenterPlayByPlay&game_id={i}&key=694cfeed58c932ee&client_code=pwhl&lang=en&league_id="
            game = return_json(url)
        except Exception as e:
            print(f"Error occurred while fetching game {i}: {e}")
            continue

        # init shootout_counter at 1 so when the first shot is taken, it will be 1 and not 0 - purely personal preference bc i know programming languages start at 0 so i could follow that standard
        # just makes it more readable if i ever get around to sharing my data
        shootout_counter = 1

        # check if "game" is type str for "error: no such game" return
        if isinstance(game, str):
            print(f"Game {i} does not exist. Skipping.")
            continue

        for event in game:
            # general structure for this is:
                # 1. figure out what the event type is
                # 2. get the details for the event
                # 3. do any additional logic, such as goalie_change
                # 4. write it to a structured dict with each field in the database table
                # 5. repeat until all events are parsed

            if event["event"] == "goalie_change":
                goalie_change = event["details"]
                # json labels are slightly different depending on if a goalie is entering or exiting so i have to get those two first
                if goalie_change["goalieGoingOut"]:
                    out = True
                    player_id = goalie_change["goalieGoingOut"]["id"]
                else:
                    out = False
                    player_id = goalie_change["goalieComingIn"]["id"]

            
                events["goalie_changes"].append({
                    "game_id": i,
                    "player_id": player_id,
                    "period": goalie_change["period"]["id"],
                    "time": utils.format_time(goalie_change["time"]),
                    "entering": out
                })

            if event["event"] == "faceoff":
                faceoff = event["details"]

                # try-catching my x/y location 
                try:
                    x_location = faceoff["xLocation"]
                    y_location = faceoff["yLocation"]
                except KeyError:
                    x_location = None
                    y_location = None
                events["faceoffs"].append({
                    "game_id": i,
                    "home_player_id": faceoff["homePlayer"]["id"],
                    "visiting_player_id": faceoff["visitingPlayer"]["id"],
                    "period": faceoff["period"]["id"],
                    "time": utils.format_time(faceoff["time"]),
                    "x_location": x_location,
                    "y_location": y_location,
                    "home_win": faceoff["homeWin"]
                })

            if event["event"] == "shot":
                shot = event["details"]

                try:
                    x_location = shot["xLocation"]
                    y_location = shot["yLocation"]
                except KeyError:
                    x_location = None
                    y_location = None

                events["shots"].append({
                    "game_id": i,
                    "shooter_id": shot["shooter"]["id"],
                    "goalie_id": shot["goalie"]["id"],
                    "period": shot["period"]["id"],
                    "time": utils.format_time(shot["time"]),
                    "is_goal": shot["isGoal"],
                    "x_location": x_location,
                    "y_location": y_location,
                    "type": shot["shotType"],
                    "quality": shot["shotQuality"]
                })

            if event["event"] == "goal":
                goal = event["details"]
                properties = goal["properties"]
                # some games don't have x/y locations for goals, so this is a try/except to account for that so it doesn't crash mid-scrape
                try:
                    x_location = goal["xLocation"]
                    y_location = goal["yLocation"]
                except KeyError:
                    x_location = None
                    y_location = None

                events["goals"].append({
                    "game_id": i,
                    "scorer_id": goal["scoredBy"]["id"],
                    "goal_id": goal["game_goal_id"],
                    "period": goal["period"]["id"],
                    "time": utils.format_time(goal["time"]),
                    "is_powerplay": properties["isPowerPlay"],
                    "is_emptynet": properties["isEmptyNet"],
                    "is_shorthanded": properties["isShortHanded"],
                    "is_insurancegoal": properties["isInsuranceGoal"],
                    "is_gamewinninggoal": properties["isGameWinningGoal"],
                    "is_penaltyshot": properties["isPenaltyShot"],
                    "x_location": x_location,
                    "y_location": y_location
                })

                # this ties back to the powerplay thing - i wanted primary/secondary to be 1/2 for ease of reading, so therefore index+1
                for index, assist in enumerate(goal["assists"]):
                    events["assists"].append({
                        "goal_id": goal["game_goal_id"],
                        "player_id": assist["id"],
                        "primary_secondary": index + 1
                    })

                for plus in goal["plus_players"]:
                    events["plus_minus"].append({
                        "goal_id": goal["game_goal_id"],
                        "player_id": plus["id"],
                        "is_plus": True
                    })

                for minus in goal["minus_players"]:
                    events["plus_minus"].append({
                        "goal_id": goal["game_goal_id"],
                        "player_id": minus["id"],
                        "is_plus": False
                    })

            if event["event"] == "penalty":
                penalty = event["details"]
                events["penalties"].append({
                    "game_id": i,
                    "taken_by_id": penalty["takenBy"]["id"],
                    "served_by_id": penalty["servedBy"]["id"],
                    "team_id": penalty["againstTeam"]["id"],
                    "penalty_id": penalty["game_penalty_id"],
                    "description": penalty["description"],
                    "period": penalty["period"]["id"],
                    "time": utils.format_time(penalty["time"]),
                    "length": penalty["minutes"],
                    "is_powerplay": penalty["isPowerPlay"],
                    "is_bench": penalty["isBench"]
                })

            if event["event"] == "hit":
                hit = event["details"]
                # sometimes it errors out because there is no onPlayer
                try:
                    on_player = hit["onPlayer"]["id"]
                except TypeError:
                    on_player = 0

                # sometimes x/y location is missing
                try:
                    x_location = hit["xLocation"]
                    y_location = hit["yLocation"]
                except KeyError:
                    x_location = None
                    y_location = None

                events["hits"].append({
                    "game_id": i,
                    "player_id": hit["player"]["id"],
                    "period": hit["period"]["id"],
                    "time": utils.format_time(hit["time"]),
                    "x_location": x_location,
                    "y_location": y_location,
                    "on_player_id": on_player
                })

            if event["event"] == "blocked_shot":
                blocked_shot = event["details"]

                try:
                    x_location = blocked_shot["xLocation"]
                    y_location = blocked_shot["yLocation"]
                except KeyError:
                    x_location = None
                    y_location = None

                events["blocked_shots"].append({
                    "game_id": i,
                    "shooter_id": blocked_shot["shooter"]["id"],
                    "blocker_id": blocked_shot["blocker"]["id"],
                    "goalie_id": blocked_shot["goalie"]["id"],
                    "period": blocked_shot["period"]["id"],
                    "time": utils.format_time(blocked_shot["time"]),
                    "x_location": x_location,
                    "y_location": y_location,
                    "type": blocked_shot["shotType"],
                    "quality": blocked_shot["shotQuality"]
                })

            if event["event"] == "shootout":
                shootout = event["details"]
                events["shootouts"].append({
                    "game_id": i,
                    "shooter_id": shootout["shooter"]["id"],
                    "goalie_id": shootout["goalie"]["id"],
                    "is_goal": shootout["isGoal"],
                    "is_gwg": shootout["isGameWinningGoal"],
                    # math.ceil(shootout_counter/2) allows for two shooutouts to each count - one per team
                    "shootout_attempt": math.ceil(shootout_counter/2)
                })

                shootout_counter += 1

            if event["event"] == "penalty_shot":
                penalty_shot = event["details"]
                events["penalty_shots"].append({
                    "game_id": i,
                    "shooter_id": penalty_shot["shooter"]["id"],
                    "goalie_id": penalty_shot["goalie"]["id"],
                    "period": penalty_shot["period"]["id"],
                    "time": utils.format_time(penalty_shot["time"]),
                    "is_goal": penalty_shot["isGoal"]
                })

    return events

def get_player_data():
    current_players = rd.get_current_players()

    players_data = {}

    for player_id in current_players:
        try:
            url = f"https://lscluster.hockeytech.com/feed/index.php?feed=statviewfeed&view=player&player_id={player_id}&season_id={config.SEASON}&site_id=0&key=446521baf8c38984&client_code=pwhl&league_id=&lang=en&statsType=standard"
            data = return_json(url)
        except Exception as e:
            print(f"Error occurred while fetching player {player_id}: {e}")
            continue


        data = data["gameByGame"][0]["sections"][0]["data"]

        toi_records = []

        #  want time in HH:MM:SS but it inserts as HH:MM:00 so i need to convert it to seconds and then back to HH:MM:SS

        for row in data:
            game_id = row["prop"]["game"]["gameLink"]
            row_data = row["row"]
            # frankly not positive a try/except is what should be used here but its function of catching key errors works perfectly, because i know there are exactly two possible keys - one for skaters and one for goalies. 
            try:
                time = row_data["ice_time_minutes_seconds"]
                converted_time = utils.convert_time_to_seconds(time)
                back_to_hhmmss = utils.convert_seconds_to_hhmmss(converted_time)
                toi_records.append((game_id, back_to_hhmmss))
            except KeyError:
                time = row_data["minutes"]
                converted_time = utils.convert_time_to_seconds(time)
                back_to_hhmmss = utils.convert_seconds_to_hhmmss(converted_time)
                toi_records.append((game_id, back_to_hhmmss))

        players_data[player_id] = toi_records
        
    return players_data
