import { chatService } from "@/services/chat.service";
import { useState } from "react";

export interface Chat {
    id: string;
    user: string;
    agent?: string;
    status: "pending" | "complete" | "error";
}

export function useChat() {
    const [chats, appendChat] = useState<Chat[]>([]);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const sendChat = async (prompt: string) => {
        const trimmedPrompt = prompt.trim();

        if (!trimmedPrompt || isLoading) {
            return;
        }

        const id = crypto.randomUUID();
        setIsLoading(true);
        setError(null);
        appendChat((currentChats) => [
            ...currentChats,
            { id, user: trimmedPrompt, status: "pending" },
        ]);

        try {
            await chatService.chatStream(trimmedPrompt, (generatedText) => {
                appendChat((currentChats) =>
                    currentChats.map((chat) =>
                        chat.id === id ? { ...chat, agent: generatedText } : chat,
                    ),
                );
            });
            appendChat((currentChats) =>
                currentChats.map((chat) =>
                    chat.id === id
                        ? { ...chat, status: "complete" }
                        : chat,
                ),
            );
        } catch {
            const message = "The model is unavailable right now. Please try again.";
            setError(message);
            appendChat((currentChats) =>
                currentChats.map((chat) =>
                    chat.id === id ? { ...chat, status: "error" } : chat,
                ),
            );
        } finally {
            setIsLoading(false);
        }
    };

    return { chats, error, isLoading, sendChat };
}
