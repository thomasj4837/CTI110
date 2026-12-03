import random
import time


def create_world() -> tuple[dict, dict, dict]:
    """Create the player, rooms, and guardians dictionaries."""
    player = {
        "name": "Explorer",
        "room": "camp",
        "hp": 30,
        "max_hp": 30,
        "score": 0,
        "keys": [],
        "inventory": {
            "potion": 2,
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
            "items": {"amulet": 1},
        },
        "gate": {
            "name": "Ruin Gate",
            "exits": {"south": "camp"},
            "items": {},
        },
    }

    guardians = {
        "shrine": {
            "name": "Moss Sentinel",
            "hp": 14,
            "min_dmg": 2,
            "max_dmg": 6,
            "reward_key": "silver key",
            "defeated": False,
        },
        "gate": {
            "name": "Stone Warden",
            "hp": 20,
            "min_dmg": 4,
            "max_dmg": 9,
            "reward_key": "brass key",
            "defeated": False,
        },
    }

    return player, rooms, guardians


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
    """Move an item from the current room into player['inventory']."""
    if not item_name:
        print("🤔 Pick up what? Try 'take rope' or 'take amulet'.")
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
    """Move an item from player['inventory'] onto the current room's floor."""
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


def show_status(player: dict, current_room: dict, guardian: dict | None) -> None:
    """Display character stats, inventory, keys, room items, and active guardian."""
    inv_items = [f"{item} x{qty}" for item, qty in player["inventory"].items() if qty > 0]
    inv_text = ", ".join(inv_items) if inv_items else "empty"

    floor_items = [f"{item} x{qty}" for item, qty in current_room["items"].items() if qty > 0]
    floor_text = ", ".join(floor_items) if floor_items else "none"

    keys_text = ", ".join(player["keys"]) if player["keys"] else "none"

    print(
        f"\n🧭 {player['name']} | 📍 {current_room['name']} | "
        f"❤️ HP: {player['hp']}/{player['max_hp']} | ⭐ Score: {player['score']}"
    )
    print(f"🎒 Inventory: {inv_text} | 🗝️ Keys: {keys_text} | 🧩 Room items: {floor_text}")

    if guardian and not guardian["defeated"]:
        print(f"👹 Guardian here: {guardian['name']} (HP: {guardian['hp']}) — type 'fight'!")


def use_potion(player: dict) -> None:
    """Consume a potion from player['inventory'] to restore HP."""
    potions = player["inventory"].get("potion", 0)
    if potions <= 0:
        print("❌ You have no potions left!")
        return

    player["inventory"]["potion"] = potions - 1
    if player["inventory"]["potion"] == 0:
        del player["inventory"]["potion"]

    healed = random.randint(9, 14)
    old_hp = player["hp"]
    player["hp"] = min(player["max_hp"], player["hp"] + healed)
    time.sleep(0.4)
    print(f"🧪 You drink a potion and recover {player['hp'] - old_hp} HP ({player['hp']}/{player['max_hp']}).")


def fight_guardian(player: dict, guardian: dict) -> bool:
    """Exchange blows with the room's guardian; returns False if player HP reaches 0."""
    if guardian["defeated"]:
        print(f"✅ The {guardian['name']} has already been defeated.")
        return True

    print(f"⚔️ You clash with the {guardian['name']}!")
    time.sleep(0.5)

    player_hit = random.randint(6, 12)
    if player["inventory"].get("torch", 0) > 0:
        player_hit += 2
        print("🔥 Your torch reveals an opening (+2 damage)!")
    if player["inventory"].get("amulet", 0) > 0:
        player_hit += 2
        print("🔮 Your amulet pulses with power (+2 damage)!")

    guardian["hp"] = max(0, guardian["hp"] - player_hit)
    player["score"] += 10
    print(f"💥 You deal {player_hit} damage to {guardian['name']} (Guardian HP: {guardian['hp']}). (+10 Score)")
    time.sleep(0.5)

    if guardian["hp"] == 0:
        guardian["defeated"] = True
        reward = guardian["reward_key"]
        if reward not in player["keys"]:
            player["keys"].append(reward)
        player["score"] += 20
        print(f"🏆 You defeated the {guardian['name']} and claimed the {reward}! (+20 Score)")
        return True

    guardian_hit = random.randint(guardian["min_dmg"], guardian["max_dmg"])
    player["hp"] = max(0, player["hp"] - guardian_hit)
    print(f"💢 The {guardian['name']} strikes back for {guardian_hit} damage! (Your HP: {player['hp']})")

    return player["hp"] > 0


def search_shrine(player: dict, room_items: dict, guardian: dict) -> None:
    """Search the shrine altar; blocked until the Moss Sentinel is defeated."""
    if not guardian["defeated"]:
        print(f"👹 The {guardian['name']} blocks the altar! Defeat it first with 'fight'.")
        return

    print("🕯️ You inspect the unguarded stone altar...")
    time.sleep(0.5)
    roll = random.randint(1, 2)
    if roll == 1:
        room_items["potion"] = room_items.get("potion", 0) + 1
        player["score"] += 5
        print("🧪 A healing potion appears on the altar! Type 'take potion' to grab it. (+5 Score)")
    else:
        bonus_hp = random.randint(3, 6)
        old_hp = player["hp"]
        player["hp"] = min(player["max_hp"], player["hp"] + bonus_hp)
        player["score"] += 5
        print(f"✨ Warm shrine light restores {player['hp'] - old_hp} HP! (+5 Score)")


def handle_turn(player: dict, rooms: dict, guardians: dict, action: str, target: str) -> str:
    """Process one parsed command and return 'continue', 'win', 'lose', or 'quit'."""
    room_key = player["room"]
    current_room = rooms[room_key]
    room_items = current_room["items"]
    guardian = guardians.get(room_key)

    if action == "quit":
        return "quit"

    if action == "inventory":
        show_status(player, current_room, guardian)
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

    if action == "fight":
        if not guardian:
            print("🕊️ There is no guardian to fight here.")
            return "continue"
        if not fight_guardian(player, guardian):
            return "lose"
        return "continue"

    if room_key == "camp":
        print("🏕️ [Camp] Paths lead 'north' (Ruin Gate) and 'east' (Shrine).")
    elif room_key == "shrine":
        if action == "search":
            search_shrine(player, room_items, guardian)
        else:
            print("⛩️ [Shrine] Try 'fight', 'search', 'take <item>', 'drop <item>', or 'west'.")
    elif room_key == "gate":
        if action == "open gate":
            if "silver key" in player["keys"] and "brass key" in player["keys"]:
                player["score"] += 30
                print("🔓 Both the silver key and brass key turn in the twin locks! You escape! (+30 Score)")
                return "win"
            missing = [k for k in ("silver key", "brass key") if k not in player["keys"]]
            print(f"🔒 Twin locks hold the gate shut. You still need: {', '.join(missing)}.")
        else:
            print("🚪 [Ruin Gate] Try 'fight', 'open gate', 'drop <item>', or 'south'.")

    return "continue"


def main() -> None:
    """Run the text-based adventure game."""
    print("🌲 Welcome to Ruin Escape: Twin Guardians!")
    time.sleep(0.4)
    raw_name = input("Enter your character's name: ").strip()

    player, rooms, guardians = create_world()
    if raw_name:
        player["name"] = raw_name

    print(f"\n✨ Defeat both guardians to claim the silver and brass keys, {player['name']}!")
    print("📜 Type 'help' at any time for commands.")

    while True:
        current_room = rooms[player["room"]]
        guardian = guardians.get(player["room"])
        show_status(player, current_room, guardian)
        action, target = parse_command(input("> "))

        if not action:
            continue

        if action == "help":
            print(
                "📜 Commands: north, south, east, west, fight, search, open gate, "
                "take <item>, drop <item>, use potion, inventory, quit"
            )
            continue

        outcome = handle_turn(player, rooms, guardians, action, target)
        if outcome == "win":
            print(f"\n🏆 Victory! Final Score: {player['score']} | HP: {player['hp']}/{player['max_hp']}")
            break
        if outcome == "lose":
            print(f"\n💀 {player['name']} was defeated by a guardian. Final Score: {player['score']}")
            break
        if outcome == "quit":
            print(f"\n👋 Goodbye, {player['name']}! Final Score: {player['score']}")
            break


if __name__ == "__main__":
    main()
    