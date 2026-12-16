import axios from "axios";

const client = axios.create({
    baseURL: "http://localhost:8080/api/v1",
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