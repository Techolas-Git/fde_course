# F1.06 build: a contact book you can add to, search, update and delete from
# Run: python3 contact_book.py
# The contacts live in memory only. In F1.07 we learn to save them to a file.

contacts = {
    "Anjali": {"phone": "98470 11111", "city": "Kochi"},
    "Arjun": {"phone": "94470 22222", "city": "Thrissur"},
}

while True:
    print("\n1) Add  2) Search  3) Update phone  4) Delete  5) List  6) Quit")
    choice = input("Choose: ").strip()

    if choice == "1":
        name = input("Name: ").strip()
        if name in contacts:
            print(f"{name} is already saved.")
        else:
            phone = input("Phone: ").strip()
            city = input("City: ").strip()
            contacts[name] = {"phone": phone, "city": city}
            print(f"Saved {name}.")

    elif choice == "2":
        name = input("Search for: ").strip()
        person = contacts.get(name)
        if person is None:
            print(f"No contact called {name}.")
        else:
            print(f"{name}: {person['phone']} ({person['city']})")

    elif choice == "3":
        name = input("Whose phone? ").strip()
        if name in contacts:
            contacts[name]["phone"] = input("New phone: ").strip()
            print(f"Updated {name}.")
        else:
            print(f"No contact called {name}.")

    elif choice == "4":
        name = input("Delete who? ").strip()
        if name in contacts:
            del contacts[name]
            print(f"Deleted {name}.")
        else:
            print(f"No contact called {name}.")

    elif choice == "5":
        print(f"{len(contacts)} contact(s):")
        for name in sorted(contacts):
            print(f"  {name:<10} {contacts[name]['phone']:<14} {contacts[name]['city']}")

    elif choice == "6":
        print("Bye!")
        break

    else:
        print("Please choose a number from 1 to 6.")
