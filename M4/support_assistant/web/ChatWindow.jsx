// The chat window. Text appears as it streams in; each reply shows its ₹ cost.
import { useEffect, useRef, useState } from "react";
import { streamChat } from "./streamChat.js";

const API = ""; // same origin. With Vite on :5173 and FastAPI on :8000, use a Vite proxy for /api

export default function ChatWindow() {
  const [conversationId, setConversationId] = useState(null);
  const [messages, setMessages] = useState([]); // {role, text, cost}
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const bottom = useRef(null);

  async function newChat() {
    const r = await fetch(API + "/api/new", { method: "POST" });
    setConversationId((await r.json()).conversation_id);
    setMessages([]);
  }
  useEffect(() => { newChat(); }, []);
  useEffect(() => { bottom.current?.scrollIntoView({ behavior: "smooth" }); }, [messages]);

  async function send(e) {
    e.preventDefault();
    const text = input.trim();
    if (!text || busy) return;
    setInput("");
    setBusy(true);
    // add the user's message and an empty assistant message that we fill as text streams in
    setMessages((m) => [...m, { role: "user", text }, { role: "assistant", text: "" }]);
    const update = (fn) => setMessages((m) => { const copy = [...m]; copy[copy.length - 1] = fn(copy[copy.length - 1]); return copy; });
    try {
      await streamChat(API + "/api/chat", { conversation_id: conversationId, message: text }, (ev) => {
        if (ev.type === "delta") update((last) => ({ ...last, text: last.text + ev.text }));
        if (ev.type === "done") update((last) => ({ ...last, cost: ev.cost_inr, tokens: ev.input_tokens + ev.output_tokens }));
        if (ev.type === "error") update((last) => ({ ...last, text: ev.message, error: true }));
      });
    } catch (err) {
      update((last) => ({ ...last, text: "Couldn't reach the server. Check it is running.", error: true }));
    }
    setBusy(false);
  }

  return (
    <div className="chat">
      <header>
        <strong>Nila Kart support</strong>
        <button onClick={newChat} disabled={busy}>New chat</button>
      </header>
      <div className="log">
        {messages.map((m, i) => (
          <div key={i} className={"msg " + m.role + (m.error ? " error" : "")}>
            <div className="bubble">{m.text || (busy && i === messages.length - 1 ? "…" : "")}</div>
            {m.cost !== undefined && <div className="meta">{m.tokens} tokens · ₹{m.cost.toFixed(4)}</div>}
          </div>
        ))}
        <div ref={bottom} />
      </div>
      <form onSubmit={send}>
        <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Ask about delivery, returns, refunds…" />
        <button disabled={busy}>Send</button>
      </form>
    </div>
  );
}
