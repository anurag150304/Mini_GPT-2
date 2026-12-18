import client, { API_BASE_URL } from "@/lib/client";

export const chatService = {
    async chat(prompt: string) {
        const res = await client.post<{ generated_text: string }>("/model/chat", { prompt });
        return res.data;
    },

    // async chatStream(prompt: string, onUpdate: (generatedText: string) => void) {
    //     const response = await fetch(`${API_BASE_URL}/model/chat/stream`, {
    //         method: "POST",
    //         headers: { "Content-Type": "application/json" },
    //         body: JSON.stringify({ prompt }),
    //     });

    //     if (!response.ok) {
    //         throw new Error("The model could not generate a response.");
    //     }

    //     if (!response.body) {
    //         throw new Error("The streaming response is unavailable.");
    //     }

    //     const reader = response.body.getReader();
    //     const decoder = new TextDecoder();
    //     let buffer = "";

    //     const readEvents = (text: string) => {
    //         buffer += text;
    //         let boundary = buffer.indexOf("\n\n");

    //         while (boundary !== -1) {
    //             const event = buffer.slice(0, boundary);
    //             buffer = buffer.slice(boundary + 2);
    //             const data = event.split("\n").find((line) => line.startsWith("data: "));

    //             if (data) {
    //                 const payload = JSON.parse(data.slice(6)) as { generated_text: string };
    //                 onUpdate(payload.generated_text);
    //             }

    //             boundary = buffer.indexOf("\n\n");
    //         }
    //     };

    //     while (true) {
    //         const { done, value } = await reader.read();
    //         if (done) {
    //             readEvents(decoder.decode());
    //             break;
    //         }

    //         readEvents(decoder.decode(value, { stream: true }));
    //     }
    // },
}
