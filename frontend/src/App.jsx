import { useEffect, useRef, useState } from "react";
import "./styles.css";

const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000";
const CATEGORIES = ["All", "UPI", "Cards", "Loans", "Policies"];
const STARTER_PROMPTS = [
"What is the UPI dispute resolution timeline?",
"What are the personal loan tenure options?",
"What is FinBase home loan interest rate?",
];

export default function App() {
const [category, setCategory] = useState("All");
const [conversationId, setConversationId] = useState(() => crypto.randomUUID());
const [input, setInput] = useState("");
const [loading, setLoading] = useState(false);
const [error, setError] = useState("");
const [messages, setMessages] = useState([
{
  role: "assistant",
  answer:
    "Ask a FinBase support question. Answers come from the indexed PDFs and include citations only when grounded.",
  grounded: null,
  sources: [],
},
]);

const bottomRef = useRef(null);

useEffect(() => {
bottomRef.current?.scrollIntoView({ behavior: "smooth" });
}, [messages, loading]);

function resetChat() {
setConversationId(crypto.randomUUID());
setError("");
setMessages([
  {
    role: "assistant",
    answer: "Started a fresh conversation.",
    grounded: null,
    sources: [],
  },
]);
}

async function sendQuestion(text) {
const question = text.trim();
if (!question || loading) return;

setError("");
setInput("");
setMessages((prev) => [...prev, { role: "user", answer: question }]);
setLoading(true);

try {
  const res = await fetch(`${API_BASE}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      question,
      conversation_id: conversationId,
      category: category === "All" ? null : category,
    }),
  });
  if (!res.ok) throw new Error(`Request failed (${res.status})`);

  const data = await res.json();
  const grounded = Boolean(data.grounded);
  setMessages((prev) => [
    ...prev,
    {
      role: "assistant",
      answer: data.answer,
      grounded,
      sources: grounded && Array.isArray(data.sources) ? data.sources : [],
    },
  ]);
} catch (err) {
  setError(err instanceof Error ? err.message : "Failed to fetch");
} finally {
  setLoading(false);
}
}

function handleSubmit(e) {
e.preventDefault();
sendQuestion(input);
}

return (
<div className="fb-shell">
  <header className="fb-header">
    <div className="fb-header-inner">
      <div className="fb-brand">
        <div className="fb-mark" aria-hidden="true">FB</div>
        <div>
          <h1 className="fb-title">FinBase Support Assistant</h1>
          <p className="fb-subtitle">Grounded RAG over 6 financial PDFs</p>
        </div>
      </div>
      <div className="fb-controls">
        <label htmlFor="category" className="fb-label">Category</label>
        <select
          id="category"
          className="fb-select"
          value={category}
          onChange={(e) => setCategory(e.target.value)}
        >
          {CATEGORIES.map((c) => (
            <option key={c} value={c}>{c}</option>
          ))}
        </select>
        <button type="button" className="fb-btn-secondary" onClick={resetChat}>
          New chat
        </button>
      </div>
    </div>
  </header>

  <main className="fb-main">
    <div className="fb-toolbar">
      <div className="fb-cat-pills" role="group" aria-label="Filter by category">
        {CATEGORIES.map((c) => (
          <button
            key={c}
            type="button"
            data-cat={c}
            className={`fb-cat-pill ${category === c ? "is-active" : ""}`}
            onClick={() => setCategory(c)}
          >
            {c}
          </button>
        ))}
      </div>
    </div>

    <div className="fb-prompts">
      {STARTER_PROMPTS.map((prompt) => (
        <button
          key={prompt}
          type="button"
          className="fb-chip"
          onClick={() => sendQuestion(prompt)}
        >
          {prompt}
        </button>
      ))}
    </div>

    <section className="fb-thread">
      {messages.map((m, i) =>
        m.role === "user" ? (
          <div key={i} className="fb-row-user">
            <div className="fb-bubble-user">{m.answer}</div>
          </div>
        ) : (
          <div key={i} className="fb-row-assistant">
            <div className="fb-card">
              {m.grounded !== null && (
                <span className={`fb-badge ${m.grounded ? "is-grounded" : "is-abstained"}`}>
                  {m.grounded ? "Grounded" : "Abstained"}
                </span>
              )}
              <p className="fb-answer">{m.answer}</p>
              {m.grounded && m.sources.length > 0 && (
                <div className="fb-sources">
                  {m.sources.map((s, idx) => (
                    <span key={idx} className="fb-source-pill">
                      {s.document} · {s.section} · p.{s.page}
                    </span>
                  ))}
                </div>
              )}
            </div>
          </div>
        )
      )}
      {loading && <div className="fb-status">Searching FinBase PDFs…</div>}
      {error && <div className="fb-error">{error}</div>}
      <div ref={bottomRef} />
    </section>

    <form className="fb-composer" onSubmit={handleSubmit}>
      <textarea
        rows={1}
        className="fb-textarea"
        value={input}
        onChange={(e) => setInput(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            sendQuestion(input);
          }
        }}
        placeholder="Ask about UPI disputes, limits, fees, or policies..."
      />
      <button type="submit" className="fb-btn-primary" disabled={loading || !input.trim()}>
        Send
      </button>
    </form>
  </main>
</div>
);
}
