import { chatService } from "@/services/chat.service";
import { useState } from "react";

interface Chat {
    user: string;
    agent: string;
}

export function useChat(): [Chat[], (prompt: string) => Promise<void>] {
    const [chats, appendChat] = useState<Chat[]>([]);

    const sendChat = async (prompt: string) => {
        const agent_res = await chatService.chat(prompt);
        const chat: Chat = { user: prompt, agent: agent_res.generated_text, };

        appendChat([...chats, chat]);
    }

    return [chats, sendChat]
}