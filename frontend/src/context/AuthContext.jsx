import { createContext, useContext, useEffect, useState } from "react";
import { getMe, loginRequest, registerRequest } from "../services/authService";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  // On page load, if a token is saved, ask the backend who it belongs to.
  useEffect(() => {
    if (!localStorage.getItem("token")) {
      setLoading(false);
      return;
    }
    getMe()
      .then(setUser)
      .catch(() => localStorage.removeItem("token"))
      .finally(() => setLoading(false));
  }, []);

  async function saveTokenAndLoadUser(tokenResponse) {
    localStorage.setItem("token", tokenResponse.access_token);
    setUser(await getMe());
  }

  async function login(email, password) {
    await saveTokenAndLoadUser(await loginRequest(email, password));
  }

  async function register(name, email, password) {
    await saveTokenAndLoadUser(await registerRequest(name, email, password));
  }

  function logout() {
    localStorage.removeItem("token");
    setUser(null);
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
