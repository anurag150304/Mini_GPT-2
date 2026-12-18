"use client";
import { useChat } from "@/hooks/useChat";
import { useEffect, useRef, useState, SubmitEvent } from "react";

export default function Home() {
  const [input, setInput] = useState("");
  const { chats, error, isLoading, sendChat } = useChat();
  const conversationEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    conversationEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [chats]);

  const sendPrompt = async (event: SubmitEvent) => {
    event.preventDefault();
    const prompt = input.trim();

    if (!prompt || isLoading) {
      return;
    }

    setInput("");
    await sendChat(prompt);
  };

  const canSend = input.trim().length > 0 && !isLoading;

  return (
    <main className="h-dvh bg-[#f5f1e8] text-[#20201d] sm:p-6">
      <div className="mx-auto flex h-full max-w-4xl flex-col overflow-hidden border border-[#cfc8bb] bg-[#fdfbf6] shadow-[0_4px_18px_rgba(31,36,42,0.08)] sm:h-[calc(100dvh-3rem)]">
        <header className="flex shrink-0 items-center justify-between border-b border-[#d9d2c5] px-4 py-4 sm:px-7">
          <div>
            <p className="text-xs font-semibold tracking-[0.18em] text-[#6f6b62] uppercase">Language model</p>
            <h1 className="mt-1 font-serif text-2xl tracking-tight text-[#1d3349]">Mini Chat GPT</h1>
          </div>
          <span className="border border-[#b7c2ca] bg-[#eef2f3] px-3 py-1 text-xs font-medium text-[#345065]">GPT-2 · 16M</span>
        </header>

        <section className="min-h-0 flex-1 overflow-y-auto overscroll-contain px-4 py-6 sm:px-10 sm:py-7" aria-live="polite">
          {chats.length === 0 ? (
            <div className="mx-auto flex max-w-lg flex-col items-center py-16 text-center sm:py-24">
              <div className="mb-6 grid h-12 w-12 place-items-center rounded-full border border-[#b7c2ca] bg-[#eef2f3] font-serif text-xl text-[#1d3349]">G</div>
              <h2 className="font-serif text-3xl tracking-tight text-[#1d3349]">Start a conversation</h2>
              <p className="mt-3 text-sm leading-6 text-[#666158]">Enter a prompt below and this small GPT-2 model will continue the text, one token at a time.</p>
            </div>
          ) : (
            <div className="mx-auto max-w-2xl space-y-8">
              {chats.map((chat) => (
                <article key={chat.id} className="space-y-4">
                  <div className="ml-auto w-fit max-w-[90%] wrap-break-word rounded-xl border border-[#1d3349] bg-[#1d3349] px-4 py-3 text-sm leading-6 whitespace-pre-wrap text-[#fbfaf6] sm:max-w-[75%]">
                    {chat.user}
                  </div>
                  <div className="w-fit max-w-[95%] wrap-break-word rounded-xl border border-[#d4dddf] border-l-2 border-l-[#7890a0] bg-[#f3f5f4] px-4 py-3 text-sm leading-6 whitespace-pre-wrap text-[#302f2b] sm:max-w-[85%]">
                    {chat.status === "pending" && !chat.agent && <span className="text-[#666158]">Generating a response…</span>}
                    {chat.status === "error" && <span className="text-[#9d3c2e]">The response could not be generated.</span>}
                    {chat.agent}
                  </div>
                </article>
              ))}
              <div ref={conversationEndRef} />
            </div>
          )}
        </section>

        <footer className="shrink-0 border-t border-[#d9d2c5] bg-[#f8f5ee] p-4 sm:px-7 sm:py-5">
          {error && <p className="mb-3 text-sm text-[#9d3c2e]" role="alert">{error}</p>}
          <form onSubmit={sendPrompt} className="mx-auto flex max-w-2xl flex-col gap-3 sm:flex-row">
            <label htmlFor="prompt" className="sr-only">Your prompt</label>
            <textarea
              name="prompt"
              id="prompt"
              rows={2}
              maxLength={4096}
              value={input}
              onChange={(event) => setInput(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault();
                  event.currentTarget.form?.requestSubmit();
                }
              }}
              placeholder="Write a prompt…"
              className="min-h-20 flex-1 resize-none rounded-xl border border-[#bcb5a9] bg-[#fffefa] px-3 py-2.5 text-sm leading-6 outline-none placeholder:text-[#8a867d] focus:border-[#345065] focus:ring-2 focus:ring-[#c5d1d8]"
            />
            <button
              type="submit"
              disabled={!canSend}
              className="w-full rounded-lg bg-[#1d3349] px-5 py-2.5 text-sm font-medium text-white transition-colors hover:bg-[#294962] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#345065] disabled:cursor-not-allowed disabled:bg-[#a7adb0] sm:w-auto sm:self-end"
            >
              {isLoading ? "Thinking" : "Send"}
            </button>
          </form>
          <p className="mx-auto mt-3 max-w-2xl text-xs text-[#79746a]">Press Enter to send · Shift + Enter for a new line</p>
        </footer>
      </div>
    </main>
  );
}
