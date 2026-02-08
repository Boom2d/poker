from aiogram import types, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from state import load_game, save_game
from game import (
    add_player,
    deal_hand,
    apply_action,
    deal_table,
    calc_winners,
    reset_round,
)

main_kb = InlineKeyboardMarkup(
    inline_keyboard=[[InlineKeyboardButton(text="Join", callback_data="join")]]
)


def view(game):
    out = "Table: " + str(game["table_cards"]) + "\nPlayers:\n"
    for n, p in game["players"].items():
        out += f"{n}: {p['action']} bank:{p['bank']}\n"
    return out


async def cmd_game(m: types.Message):
    game = load_game(m.chat.id)
    await m.answer(view(game), reply_markup=main_kb)


async def join(cb: types.CallbackQuery):
    game = load_game(cb.message.chat.id)
    name = cb.from_user.first_name

    add_player(game, name)
    deal_hand(game, name)

    game["current_turn"] = name
    save_game(game)

    await cb.message.edit_text(view(game))
    await show_buttons(cb.message, name)


async def show_buttons(msg, name):
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Check", callback_data="check"),
                InlineKeyboardButton(text="Raise", callback_data="raise"),
                InlineKeyboardButton(text="Fold", callback_data="fold"),
            ]
        ]
    )
    await msg.answer(f"{name} turn", reply_markup=kb)


async def action(cb: types.CallbackQuery):
    game = load_game(cb.message.chat.id)
    name = cb.from_user.first_name

    if name != game["current_turn"]:
        await cb.answer("Not your turn")
        return

    apply_action(game, name, Action[cb.data.upper()])

    # round finished?
    if all(p["action"] != "NONE" for p in game["players"].values()):
        if len(game["table_cards"]) < 5:
            deal_table(game)
        else:
            winners = calc_winners(game)
            await cb.message.answer(f"Winners: {winners}")
            reset_round(game)

    save_game(game)
    await cb.message.edit_text(view(game))

    nxt = game["current_turn"]
    if nxt:
        await show_buttons(cb.message, nxt)


def register_handlers(dp: Dispatcher):
    dp.message.register(cmd_game, Command("game"))
    dp.callback_query.register(join, F.data == "join")
    dp.callback_query.register(action, F.data.in_(["check", "raise", "fold"]))
