// ─────────────────────────────────────────────────────────────────────────────
// AI-GENERATED CODE: REVIEW BEFORE YOU ACCEPT IT
// Prompt given to the AI tool:
//   "Make a React TypeScript component for a shopping list.
//    I can type an item and add it, tick items off, and see how many are left."
// It looks fine and it compiles. Run it, then review it with the checklist.
// ─────────────────────────────────────────────────────────────────────────────
import { useState } from "react";

interface Item {
  id: number;
  name: string;
  bought: boolean;
}

export default function ShoppingList() {
  const [items, setItems] = useState<Item[]>([
    { id: 1, name: "Rice (5 kg)", bought: false },
    { id: 2, name: "Coconut oil", bought: true },
  ]);
  const [text, setText] = useState("");

  const addItem = () => {
    if (text.trim() === "") return;
    items.push({ id: Date.now(), name: text.trim(), bought: false });
    setItems(items);
    setText("");
  };

  const toggle = (id: number) => {
    const item = items.find((i) => i.id === id);
    if (item) {
      item.bought = !item.bought;
      setItems(items);
    }
  };

  const left = items.filter((i) => !i.bought).length;

  return (
    <div className="card">
      <h2>Shopping list</h2>
      <input value={text} onChange={(e) => setText(e.target.value)} placeholder="Add an item" aria-label="Item" />
      <button onClick={addItem}>Add</button>
      <ul>
        {items.map((item) => (
          <li>
            <label>
              <input type="checkbox" checked={item.bought} onChange={() => toggle(item.id)} />
              {item.name}
            </label>
          </li>
        ))}
      </ul>
      <p id="left">{left} left to buy</p>
    </div>
  );
}
