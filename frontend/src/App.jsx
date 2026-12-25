import { useState } from "react";
import "./App.css";

const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000";
const CATEGORIES = ["All", "UPI", "Cards", "Loans", "Accounts", "Disputes"];

export default function App() {
const [question, setQuestion] = useState("");
const [category, setCategory] = useState("All");
const [conversationId] = useState(() => `web-${Date.now()}`);
const [messages, setMessages] = useState([
{
  role: "assistant",
  text: "Ask a FinBase support question. Answers are grounded in the indexed PDFs and cite document, section, and page.",
  sources: [],
  grounded: true,
},
]);
const [loading, setLoading] = useState(false);
const [error, setError] = useState("");

async function handleSubmit(e) {
e.preventDefault();
const trimmed = question.trim();
if (!trimmed || loading) return;

setError("");
setMessages((prev) => [...prev, { role: "user", text: trimmed }]);
setQuestion("");
setLoading(true);

try {
  const payload = {
    question: trimmed,
    conversation_id: conversationId,
  };
  if (category !== "All") {
    payload.category = category;
  }

  const res = await fetch(`${API_BASE}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    const detail = await res.text();
    throw new Error(`HTTP ${res.status}: ${detail}`);
  }

  const data = await res.json();
  setMessages((prev) => [
    ...prev,
    {
      role: "assistant",
      text: data.answer || "No answer returned.",
      sources: Array.isArray(data.sources) ? data.sources : [],
      grounded: Boolean(data.grounded),
    },
  ]);
} catch (err) {
  setError(err.message || "Failed to reach FinBase backend.");
} finally {
  setLoading(false);
}
}

return (
<main className="fb-shell">
  <header className="fb-header">
    <div>
      <h1>FinBase Support Assistant</h1>
      <p className="fb-sub">Grounded RAG over 6 financial PDFs</p>
    </div>
    <label className="fb-filter">
      Category
      <select value={category} onChange={(e) => setCategory(e.target.value)}>
        {CATEGORIES.map((c) => (
          <option key={c} value={c}>
            {c}
          </option>
        ))}
      </select>
    </label>
  </header>

  <section className="fb-messages" aria-live="polite">
    {messages.map((m, idx) => (
      <article key={idx} className={`fb-msg fb-${m.role}`}>
        <div className="fb-text">{m.text}</div>
        {m.role === "assistant" && m.grounded && m.sources && m.sources.length > 0 && (
          <ul className="fb-sources">
            {m.sources.map((s, i) => (
              <li key={i}>
                {s.document} · {s.section} · p.{s.page}
              </li>
            ))}
          </ul>
        )}
      </article>
    ))}
    {loading && <div className="fb-status">Searching knowledge base...</div>}
    {error && <div className="fb-error">{error}</div>}
  </section>

  <form className="fb-form" onSubmit={handleSubmit}>
    <input
      type="text"
      value={question}
      onChange={(e) => setQuestion(e.target.value)}
      placeholder="Ask about UPI disputes, limits, fees, or policies..."
      disabled={loading}
    />
    <button type="submit" disabled={loading || !question.trim()}>
      Send
    </button>
  </form>
</main>
);
}
