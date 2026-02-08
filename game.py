from dealer import Dealer
from player import Action

dealer = Dealer()


def add_player(game, name):
    if name in game["players"]:
        return False

    game["players"][name] = {
        "hand": [],
        "action": "NONE",
        "bank": 1000,
        "bid": 0,
        "score": 0,
        "combination": "",
    }
    return True


def deal_hand(game, name):
    p = game["players"][name]
    if not p["hand"]:
        p["hand"] = dealer.deal_cards(2)


def next_player(game):
    names = list(game["players"].keys())
    if not names:
        return None

    if game["current_turn"] not in names:
        return names[0]

    i = names.index(game["current_turn"])
    return names[(i + 1) % len(names)]


def apply_action(game, name, action: Action):
    p = game["players"][name]
    p["action"] = action.value

    if action == Action.RAISE:
        game["bid"] *= 2
    elif action == Action.CALL:
        p["bid"] = game["bid"]

    game["current_turn"] = next_player(game)


def deal_table(game):
    if not game["table_cards"]:
        game["table_cards"] = dealer.deal_cards(3)
    elif len(game["table_cards"]) < 5:
        game["table_cards"].append(dealer.deal_cards(1)[0])


def calc_winners(game):
    for p in game["players"].values():
        if p["action"] != "FOLD":
            p["score"], p["combination"] = dealer.calc_score(
                p["hand"] + game["table_cards"]
            )

    max_score = max(p["score"] for p in game["players"].values())
    return [
        n
        for n, p in game["players"].items()
        if p["score"] == max_score and p["score"] > 0
    ]


def reset_round(game):
    dealer.shuffle_deck()
    game["table_cards"] = []
    game["bid"] = 20
    game["phase"] = "WAITING"
    game["current_turn"] = None

    for p in game["players"].values():
        p.update(
            {"hand": [], "action": "NONE", "bid": 0, "score": 0, "combination": ""}
        )
