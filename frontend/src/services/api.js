import axios from "axios";

// One shared Axios instance. Every service file uses it,
// so the base URL (and later the JWT header) is set in one place.
const api = axios.create({
    baseURL: import.meta.env.VITE_API_URL,
    timeout: 10000,
});

export default api;