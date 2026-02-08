import boto3
import json
import os
from decimal import Decimal

TABLE = os.getenv("DYNAMO_TABLE", "poker_games")
db = boto3.resource("dynamodb")
table = db.Table(TABLE)


def _dec(obj):
    if isinstance(obj, list):
        return [_dec(i) for i in obj]
    if isinstance(obj, dict):
        return {k: _dec(v) for k, v in obj.items()}
    if isinstance(obj, float):
        return Decimal(str(obj))
    return obj


def load_game(chat_id: int):
    r = table.get_item(Key={"chat_id": str(chat_id)})
    if "Item" not in r:
        return new_game(chat_id)
    return r["Item"]


def save_game(game: dict):
    table.put_item(Item=_dec(game))


def new_game(chat_id: int):
    game = {
        "chat_id": str(chat_id),
        "players": {},
        "table_cards": [],
        "phase": "WAITING",
        "bid": 20,
        "bank": 0,
        "blind_pos": 0,
        "current_turn": None,
    }
    save_game(game)
    return game
