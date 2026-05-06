import { createContext, useContext, useEffect, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";

import {
  clearStoredSession,
  readStoredUser,
  refreshAccessToken,
  registerAuthFailureHandler,
  setAccessToken,
  writeStoredUser,
} from "../api/client";
import { fetchProfile, loginUser, logoutUser, signupUser } from "../api/services";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const navigate = useNavigate();
  const location = useLocation();
  const [user, setUser] = useState(readStoredUser() ?? null);
  const [isReady, setIsReady] = useState(false);

  useEffect(() => {
    function handleAuthFailure() {
      clearStoredSession();
      setUser(null);

      if (location.pathname !== "/login" && location.pathname !== "/signup") {
        navigate("/login", { replace: true });
      }
    }

    registerAuthFailureHandler(handleAuthFailure);

    return () => {
      registerAuthFailureHandler(null);
    };
  }, [location.pathname, navigate]);

  useEffect(() => {
    let isCancelled = false;

    async function bootstrap() {
      const storedUser = readStoredUser();
      if (!storedUser) {
        if (!isCancelled) {
          setIsReady(true);
        }
        return;
      }

      try {
        await refreshAccessToken({ suppressAuthFailure: true });
        const profile = await fetchProfile();
        if (isCancelled) {
          return;
        }

        writeStoredUser(profile);
        setUser(profile);
      } catch {
        clearStoredSession();
        if (!isCancelled) {
          setUser(null);
        }
      } finally {
        if (!isCancelled) {
          setIsReady(true);
        }
      }
    }

    bootstrap();

    return () => {
      isCancelled = true;
    };
  }, []);

  async function login(credentials) {
    const session = await loginUser(credentials);
    setAccessToken(session.access);
    writeStoredUser(session.user);
    setUser(session.user);
    return session.user;
  }

  async function signup(payload) {
    await signupUser(payload);
    return login({ email: payload.email, password: payload.password });
  }

  async function logout() {
    try {
      await logoutUser();
    } catch {
      // Clearing local auth state is sufficient if the server-side logout fails.
    }

    clearStoredSession();
    setUser(null);
    navigate("/login", { replace: true });
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        isReady,
        isAdmin: user?.role === "ADMIN",
        login,
        signup,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider.");
  }
  return context;
}
