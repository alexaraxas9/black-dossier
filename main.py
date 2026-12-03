import os
import json
import logging
from pathlib import Path

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

# ==============================
# CONFIGURATION
# ==============================

TOKEN = os.environ["BOT_TOKEN"]

DATA_DIR = Path("data")
DATA_FILE = DATA_DIR / "progress.json"

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

# ==============================
# DATA SYSTEM
# ==============================

def load_data():
    DATA_DIR.mkdir(exist_ok=True)

    if not DATA_FILE.exists():
        return {}

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return {}


def save_data(data):
    DATA_DIR.mkdir(exist_ok=True)

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def get_player(user_id):
    data = load_data()
    uid = str(user_id)

    if uid not in data:
        data[uid] = {
            "chapter": 0,
            "evidence": [],
            "suspects": [],
            "completed": False,
        }
        save_data(data)

    return data[uid]


def update_player(user_id, player):
    data = load_data()
    data[str(user_id)] = player
    save_data(data)


# ==============================
# KEYBOARDS
# ==============================

def main_menu():
    keyboard = [
        [InlineKeyboardButton("🗂 START INVESTIGATION", callback_data="start")],
        [InlineKeyboardButton("📁 MY CASE FILES", callback_data="files")],
        [InlineKeyboardButton("📊 INVESTIGATION STATUS", callback_data="status")],
        [InlineKeyboardButton("❔ HOW TO PLAY", callback_data="help")],
    ]

    return InlineKeyboardMarkup(keyboard)


def case_menu():
    keyboard = [
        [InlineKeyboardButton("📄 CASE DOSSIER", callback_data="dossier")],
        [InlineKeyboardButton("🔎 CRIME SCENE", callback_data="crime_scene")],
        [InlineKeyboardButton("🧪 EXAMINE EVIDENCE", callback_data="evidence")],
        [InlineKeyboardButton("📂 EVIDENCE LOCKER", callback_data="locker")],
        [InlineKeyboardButton("⬅ BACK TO MENU", callback_data="home")],
    ]

    return InlineKeyboardMarkup(keyboard)


# ==============================
# START COMMAND
# ==============================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    get_player(user.id)

    text = (
        "BLACK DOSSIER\n"
        "CRIMINAL INVESTIGATION SIMULATOR\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "CLASSIFIED INVESTIGATION UNIT\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "Welcome, Investigator.\n\n"
        "Your assignment is waiting.\n"
        "Every detail matters. Every statement\n"
        "must be examined. Trust no assumption.\n\n"
        "CASE STATUS: UNASSIGNED"
    )

    await update.message.reply_text(
        text,
        reply_markup=main_menu()
    )


# ==============================
# CALLBACK HANDLER
# ==============================

async def button_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    player = get_player(user_id)

    if query.data == "home":
        await query.edit_message_text(
            "BLACK DOSSIER\n\n"
            "Select an option:",
            reply_markup=main_menu()
        )

    elif query.data == "start":
        await query.edit_message_text(
            "CASE 001 — THE SILENT WITNESS\n\n"
            "CLASSIFICATION: CONFIDENTIAL\n"
            "STATUS: ACTIVE INVESTIGATION\n\n"
            "A suspicious death has been reported.\n"
            "Your task is to examine the scene,\n"
            "collect evidence, and identify the truth.\n\n"
            "Proceed carefully, Investigator.",
            reply_markup=case_menu()
        )

    elif query.data == "dossier":
        await query.edit_message_text(
            "📄 CASE DOSSIER — 001\n\n"
            "CASE NAME: THE SILENT WITNESS\n"
            "VICTIM: Adrian Cole\n"
            "AGE: 34\n"
            "OCCUPATION: Investigative Journalist\n"
            "LOCATION: Apartment 17B\n"
            "DATE FOUND: 21 November 2026\n\n"
            "INITIAL REPORT:\n"
            "The victim was found deceased inside "
            "his apartment. No forced entry was "
            "immediately reported.\n\n"
            "The cause and circumstances of death "
            "remain under investigation.",
            reply_markup=case_menu()
        )

    elif query.data == "crime_scene":
        await query.edit_message_text(
            "🔎 CRIME SCENE REPORT\n\n"
            "LOCATION: Apartment 17B\n"
            "ROOM: Living Room\n\n"
            "INITIAL OBSERVATIONS:\n\n"
            "1. The front door was locked.\n"
            "2. A drinking glass was found near "
            "the sofa.\n"
            "3. A desk drawer was left open.\n"
            "4. The victim's phone was missing.\n"
            "5. A wall clock had stopped.\n\n"
            "These observations are preliminary. "
            "Do not assume they explain the crime.",
            reply_markup=case_menu()
        )

    elif query.data == "evidence":
        keyboard = [
            [InlineKeyboardButton("E-001 | Drinking Glass", callback_data="e001")],
            [InlineKeyboardButton("E-002 | Broken Watch", callback_data="e002")],
            [InlineKeyboardButton("E-003 | Torn Paper", callback_data="e003")],
            [InlineKeyboardButton("E-004 | Desk Drawer", callback_data="e004")],
            [InlineKeyboardButton("E-005 | Unknown Fingerprint", callback_data="e005")],
            [InlineKeyboardButton("⬅ BACK", callback_data="start")],
        ]

        await query.edit_message_text(
            "🧪 EVIDENCE EXAMINATION\n\n"
            "Select an evidence item to examine:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif query.data.startswith("e00"):
        evidence = {
            "e001": (
                "E-001 — DRINKING GLASS\n\n"
                "A transparent drinking glass was "
                "recovered near the sofa.\n\n"
                "Laboratory examination is pending."
            ),
            "e002": (
                "E-002 — BROKEN WATCH\n\n"
                "A damaged wristwatch was recovered "
                "beside the victim.\n\n"
                "The displayed time is 21:17.\n"
                "It has not yet been established "
                "whether this is the time of damage."
            ),
            "e003": (
                "E-003 — TORN PAPER\n\n"
                "A torn piece of paper was recovered "
                "from the desk.\n\n"
                "Part of a handwritten message "
                "remains visible."
            ),
            "e004": (
                "E-004 — DESK DRAWER\n\n"
                "The drawer was found partially open.\n\n"
                "Its contents appear disturbed.\n"
                "A complete inventory is required."
            ),
            "e005": (
                "E-005 — UNKNOWN FINGERPRINT\n\n"
                "A partial fingerprint was recovered "
                "from the drinking glass.\n\n"
                "The identity of its owner has "
                "not been established."
            ),
        }

        item = evidence.get(query.data)

        if item:
            if query.data not in player["evidence"]:
                player["evidence"].append(query.data)
                update_player(user_id, player)

            await query.edit_message_text(
                item,
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("⬅ BACK TO EVIDENCE", callback_data="evidence")],
                    [InlineKeyboardButton("📂 EVIDENCE LOCKER", callback_data="locker")],
                ])
            )

    elif query.data == "locker":
        collected = player["evidence"]

        if collected:
            evidence_list = "\n".join(
                f"• {item.upper()}" for item in collected
            )
        else:
            evidence_list = "No evidence collected yet."

        await query.edit_message_text(
            "📂 EVIDENCE LOCKER\n\n"
            f"{evidence_list}\n\n"
            "All collected evidence is recorded "
            "in your investigation file.",
            reply_markup=case_menu()
        )

    elif query.data == "files":
        await query.edit_message_text(
            "📁 MY CASE FILES\n\n"
            "CASE 001 — THE SILENT WITNESS\n"
            "STATUS: ACTIVE\n\n"
            "Your investigation progress is saved.",
            reply_markup=main_menu()
        )

    elif query.data == "status":
        await query.edit_message_text(
            "📊 INVESTIGATION STATUS\n\n"
            f"Evidence collected: {len(player['evidence'])}/5\n"
            f"Chapter: {player['chapter']}\n"
            f"Case completed: {'YES' if player['completed'] else 'NO'}",
            reply_markup=main_menu()
        )

    elif query.data == "help":
        await query.edit_message_text(
            "❔ HOW TO PLAY\n\n"
            "1. Read the case dossier.\n"
            "2. Examine the crime scene.\n"
            "3. Collect available evidence.\n"
            "4. Review your evidence locker.\n"
            "5. Use the information to investigate.\n\n"
            "Your progress is saved automatically.",
            reply_markup=main_menu()
        )


# ==============================
# MAIN
# ==============================

def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))

    print("BLACK DOSSIER BOT IS RUNNING")

    app.run_polling()


if __name__ == "__main__":
    main()
