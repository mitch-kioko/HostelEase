from hostelease.menu import Menu
from hostelease.storage import JsonStorage


def main():
    menu = Menu(JsonStorage("hostel_data.json"))
    try:
        menu.run()
    except (KeyboardInterrupt, EOFError):
        print("\nExited. Changes made so far were already saved.")


if __name__ == "__main__":
    main()