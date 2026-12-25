'use client';
import { useEffect, useRef, useState } from 'react';
import { sendChat } from '@/lib/api';

const IDEAS = [
  'Je mets quoi pour un entretien demain ?',
  'Avec quoi porter mon jean ?',
  'Que manque-t-il à ma garde-robe ?',
];

export default function ChatPage() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [waiting, setWaiting] = useState(false);
  const [error, setError] = useState('');
  const end = useRef(null);

  useEffect(() => {
    if (messages.length) end.current.scrollIntoView({ block: 'end' });
  }, [messages, waiting, error]);

  const send = async (text) => {
    const message = text.trim();
    if (!message || waiting) return;
    setMessages([...messages, { role: 'user', content: message }]);
    setInput('');
    setError('');
    setWaiting(true);
    try {
      const { reply } = await sendChat(message, messages.slice(-20));
      setMessages((current) => [...current, { role: 'assistant', content: reply }]);
    } catch (e) {
      // Put the question back so it can be sent again
      setMessages(messages);
      setInput(message);
      setError(e.message);
    } finally {
      setWaiting(false);
    }
  };

  return (
    <div className="mx-auto flex w-full max-w-2xl flex-1 flex-col">
      <h1 className="title text-4xl sm:text-5xl">Styliste</h1>
      <p className="mt-2 text-soft">Il connaît ta garde-robe et la météo du jour.</p>

      <div className="flex-1 py-8" aria-live="polite">
        {messages.length === 0 && !waiting && (
          <ul className="grid justify-items-start gap-2">
            {IDEAS.map((idea) => (
              <li key={idea}>
                <button className="btn text-left" onClick={() => send(idea)}>{idea}</button>
              </li>
            ))}
          </ul>
        )}
        <ol className="grid gap-5">
          {messages.map((message, i) => (
            <li
              key={i}
              className={
                message.role === 'user'
                  ? 'max-w-[85%] justify-self-end rounded-lg bg-ink px-4 py-2.5 text-white'
                  : 'max-w-prose text-lg leading-relaxed whitespace-pre-line'
              }
            >
              <span className="sr-only">{message.role === 'user' ? 'Toi : ' : 'Styliste : '}</span>
              {message.content}
            </li>
          ))}
        </ol>
        {waiting && <p className="mt-5 text-soft">Je regarde ta garde-robe…</p>}
        {error && <p role="alert" className="mt-5 text-alert">{error}</p>}
        <div ref={end} className="scroll-mb-28" />
      </div>

      <form
        onSubmit={(event) => {
          event.preventDefault();
          send(input);
        }}
        className="sticky bottom-0 flex gap-2 border-t border-line bg-paper py-4"
      >
        <label htmlFor="message" className="sr-only">Ta question</label>
        <input id="message" value={input} onChange={(e) => setInput(e.target.value)} maxLength={2000} autoComplete="off" placeholder="Demande un conseil" className="field flex-1" />
        <button className="btn btn-primary" disabled={waiting || !input.trim()}>Envoyer</button>
      </form>
    </div>
  );
}
