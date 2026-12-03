# Thomas Jonathan
# 03Dec2026
# Final Project: Text Based Python Game
# Mini Dungeon Escape



import random
import time


def create_world() -> tuple[dict, dict]:
    """Create the player dictionary and the rooms dictionary with ground items."""
    player = {
        "name": "Explorer",
        "room": "camp",
        "hp": 25,
        "max_hp": 25,
        "score": 0,
        "has_key": False,
        "inventory": {
            "potion": 1,
            "torch": 1,
        },
    }

    rooms = {
        "camp": {
            "name": "Camp",
            "exits": {"north": "gate", "east": "shrine"},
            "items": {"rope": 1},
        },
        "shrine": {
            "name": "Shrine",
            "exits": {"west": "camp"},
            "items": {"potion": 1, "amulet": 1},
        },
        "gate": {
            "name": "Ruin Gate",
            "exits": {"south": "camp"},
            "items": {},
        },
    }
    return player, rooms


def parse_command(raw_input: str) -> tuple[str, str]:
    """Return (action, target) from raw input."""
    cleaned = " ".join(raw_input.strip().lower().split())
    if not cleaned:
        return ("", "")

    direct_aliases = {
        "n": ("move", "north"),
        "north": ("move", "north"),
        "go north": ("move", "north"),
        "s": ("move", "south"),
        "south": ("move", "south"),
        "go south": ("move", "south"),
        "e": ("move", "east"),
        "east": ("move", "east"),
        "go east": ("move", "east"),
        "w": ("move", "west"),
        "west": ("move", "west"),
        "go west": ("move", "west"),
        "inv": ("inventory", ""),
        "i": ("inventory", ""),
        "inventory": ("inventory", ""),
        "heal": ("use", "potion"),
        "drink potion": ("use", "potion"),
        "use potion": ("use", "potion"),
        "attack": ("fight", ""),
        "fight": ("fight", ""),
        "search": ("search", ""),
        "open gate": ("open gate", ""),
        "unlock": ("open gate", ""),
        "help": ("help", ""),
        "q": ("quit", ""),
        "quit": ("quit", ""),
    }
    if cleaned in direct_aliases:
        return direct_aliases[cleaned]

    for prefix in ("pick up ", "pickup ", "take ", "get "):
        if cleaned.startswith(prefix):
            return ("take", cleaned[len(prefix):].strip())

    if cleaned.startswith("drop "):
        return ("drop", cleaned[5:].strip())

    return (cleaned, "")


def pickup_item(player: dict, room_items: dict, item_name: str) -> None:
    """Move an item from the current room's items dictionary into player['inventory']."""
    if not item_name:
        print("🤔 Pick up what? Try 'take rope' or 'take potion'.")
        return

    available = room_items.get(item_name, 0)
    if available <= 0:
        print(f"❌ There is no '{item_name}' here.")
        return

    time.sleep(0.3)
    room_items[item_name] = available - 1
    if room_items[item_name] == 0:
        del room_items[item_name]

    player["inventory"][item_name] = player["inventory"].get(item_name, 0) + 1
    player["score"] += 5
    print(f"🎒 You picked up '{item_name}'! (+5 Score)")


def drop_item(player: dict, room_items: dict, item_name: str) -> None:
    """Move an item from player['inventory'] into the current room's items dictionary."""
    if not item_name:
        print("🤔 Drop what? Try 'drop rope' or 'drop potion'.")
        return

    held = player["inventory"].get(item_name, 0)
    if held <= 0:
        print(f"❌ You don't have '{item_name}' in your inventory.")
        return

    time.sleep(0.3)
    player["inventory"][item_name] = held - 1
    if player["inventory"][item_name] == 0:
        del player["inventory"][item_name]

    room_items[item_name] = room_items.get(item_name, 0) + 1
    player["score"] = max(0, player["score"] - 2)
    print(f"📦 You dropped '{item_name}' on the ground. (-2 Score)")


def show_status(player: dict, current_room: dict) -> None:
    """Display character stats, inventory dictionary, and visible room items."""
    inv_items = [f"{item} x{qty}" for item, qty in player["inventory"].items() if qty > 0]
    inv_text = ", ".join(inv_items) if inv_items else "empty"

    floor_items = [f"{item} x{qty}" for item, qty in current_room["items"].items() if qty > 0]
    floor_text = ", ".join(floor_items) if floor_items else "none"

    print(
        f"\n🧭 {player['name']} | 📍 {current_room['name']} | "
        f"❤️ HP: {player['hp']}/{player['max_hp']} | ⭐ Score: {player['score']}"
    )
    print(f"🎒 Inventory: {inv_text} | 🧩 Room items: {floor_text}")


def use_potion(player: dict) -> None:
    """Consume a potion from player['inventory'] to restore HP."""
    potions = player["inventory"].get("potion", 0)
    if potions <= 0:
        print("❌ You have no potions left!")
        return

    player["inventory"]["potion"] = potions - 1
    if player["inventory"]["potion"] == 0:
        del player["inventory"]["potion"]

    healed = random.randint(8, 12)
    old_hp = player["hp"]
    player["hp"] = min(player["max_hp"], player["hp"] + healed)
    time.sleep(0.4)
    print(f"🧪 You drink a potion and recover {player['hp'] - old_hp} HP ({player['hp']}/{player['max_hp']}).")


def search_shrine(player: dict, room_items: dict) -> None:
    """Search the shrine and randomly grant key, HP, or place a potion on the altar."""
    print("🕯️ You inspect the carved stone altar...")
    time.sleep(0.6)
    roll = random.randint(1, 3)

    if roll == 1 and not player["has_key"]:
        player["has_key"] = True
        player["score"] += 15
        print("🗝️ You find a brass gate key beneath the altar! (+15 Score)")
    elif roll == 2:
        room_items["potion"] = room_items.get("potion", 0) + 1
        player["score"] += 5
        print("🧪 A healing potion appears on the altar! Type 'take potion' to grab it. (+5 Score)")
    else:
        bonus_hp = random.randint(2, 5)
        old_hp = player["hp"]
        player["hp"] = min(player["max_hp"], player["hp"] + bonus_hp)
        player["score"] += 5
        print(f"✨ Warm light restores {player['hp'] - old_hp} HP! (+5 Score)")


def fight_guardian(player: dict) -> bool:
    """Run combat against the gate guardian; returns False if the player reaches 0 HP."""
    print("⚔️ You engage the Ruin Guardian!")
    time.sleep(0.5)

    player_hit = random.randint(6, 12)
    guardian_hit = random.randint(4, 9)

    if player["inventory"].get("torch", 0) > 0:
        player_hit += 2
        print("🔥 Holding your torch reveals a weak spot (+2 damage)!")

    player["hp"] -= guardian_hit
    player["score"] += 10
    print(f"💥 You hit for {player_hit} damage while taking {guardian_hit} damage (+10 Score).")
    time.sleep(0.5)

    if player["hp"] <= 0:
        player["hp"] = 0
        return False

    if not player["has_key"]:
        player["has_key"] = True
        print("🗝️ The guardian drops a brass gate key as it steps aside!")

    return True


def handle_turn(player: dict, rooms: dict, action: str, target: str) -> str:
    """Handle a single parsed command and return 'continue', 'win', 'lose', or 'quit'."""
    room_key = player["room"]
    current_room = rooms[room_key]
    room_items = current_room["items"]

    if action == "quit":
        return "quit"

    if action == "inventory":
        show_status(player, current_room)
        return "continue"

    if action == "take":
        pickup_item(player, room_items, target)
        return "continue"

    if action == "drop":
        drop_item(player, room_items, target)
        return "continue"

    if action == "use" and target == "potion":
        use_potion(player)
        return "continue"

    if action == "move":
        if target in current_room["exits"]:
            player["room"] = current_room["exits"][target]
            player["score"] += 5
            print(f"🚶 You travel {target} to {rooms[player['room']]['name']}.")
        else:
            print(f"🚫 You can't go '{target}' from here.")
        return "continue"

    if room_key == "camp":
        print("🏕️ [Camp] Paths lead 'north' (Ruin Gate) and 'east' (Shrine).")
    elif room_key == "shrine":
        if action == "search":
            search_shrine(player, room_items)
        else:
            print("⛩️ [Shrine] Try 'search', 'take <item>', 'drop <item>', or 'west'.")
    elif room_key == "gate":
        if action == "fight":
            if not fight_guardian(player):
                return "lose"
        elif action == "open gate":
            if player["has_key"]:
                player["score"] += 25
                print("🔓 The brass key unlocks the Ruin Gate! (+25 Score)")
                return "win"
            print("🔒 The gate is locked. Search the shrine or fight the guardian.")
        else:
            print("🚪 [Ruin Gate] Try 'fight', 'open gate', 'drop <item>', or 'south'.")

    return "continue"


def main() -> None:
    """Run the text-based adventure game."""
    print("🌲 Welcome to Ruin Escape!")
    time.sleep(0.4)
    raw_name = input("Enter your character's name: ").strip()

    player, rooms = create_world()
    if raw_name:
        player["name"] = raw_name

    print(f"\n✨ Adventure begins for {player['name']}! Type 'help' for commands.")

    while True:
        current_room = rooms[player["room"]]
        show_status(player, current_room)
        action, target = parse_command(input("> "))

        if not action:
            continue

        if action == "help":
            print(
                "📜 Commands: north, south, east, west, take <item>, drop <item>, "
                "use potion, search, fight, open gate, inventory, quit"
            )
            continue

        outcome = handle_turn(player, rooms, action, target)
        if outcome == "win":
            print(f"\n🏆 Victory! Final Score: {player['score']} | HP: {player['hp']}/{player['max_hp']}")
            break
        if outcome == "lose":
            print(f"\n💀 {player['name']} fell in the ruins. Final Score: {player['score']}")
            break
        if outcome == "quit":
            print(f"\n👋 Goodbye, {player['name']}! Final Score: {player['score']}")
            break


if __name__ == "__main__":
    main()