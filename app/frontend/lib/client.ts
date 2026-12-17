import axios from "axios";

export const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8080/api/v1";

const client = axios.create({
    baseURL: API_BASE_URL,
});

client.interceptors.response.use(
    (response) => response,
    (error) => {

        if (error.response) {
            // Server responded with an error status
            console.error("API Error:", error.response.data);

        } else if (error.request) {
            // Request sent, but no response received
            console.error("Server is not responding.");

        } else {
            // Something went wrong while configuring the request
            console.error("Request Error:", error.message);
        }

        return Promise.reject(error);
    }
);

export default client;
