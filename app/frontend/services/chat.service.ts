import client from "@/lib/axios";

export const chatService = {
    async chat(prompt: string) {
        const res = await client.post<{ generated_text: string }>("/model/chat", { prompt });
        return res.data;
    }
}