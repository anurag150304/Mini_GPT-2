"use client";
import { useChat } from "@/hooks/useChat";
import { useState } from "react";

export default function Home() {
  const [input, setInput] = useState<string>("");
  const [chats, sendChat] = useChat();
  const sendPrompt = async () => {
    await sendChat(input);
    setInput("");
  }

  console.log(chats)

  return <div>
    <input
      type="text"
      name="prompt"
      id="prompt"
      value={input}
      onChange={(e) => setInput(e.target.value)}
    />
    <button onClick={sendPrompt}>Send</button>
  </div>;
}