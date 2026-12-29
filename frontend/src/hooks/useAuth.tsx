"use client";

/** Who is logged in, shared with every page. */

import { createContext, useCallback, useContext, useEffect, useState } from "react";
import type { AuthResponse, User } from "@/types";
import { ApiError, authApi, clearTokens, hasSession, setTokens } from "@/lib/api";

interface AuthContextType {
  user: User | null;
  /** "offline": a session exists but the backend is not answering. */
  status: "loading" | "in" | "out" | "offline";
  login: (email: string, password: string) => Promise<void>;
  register: (name: string, email: string, password: string) => Promise<void>;
  logout: () => void;
  retry: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [status, setStatus] = useState<AuthContextType["status"]>("loading");

  const check = useCallback(async () => {
    if (!hasSession()) return setStatus("out");
    try {
      setUser(await authApi.me());
      setStatus("in");
    } catch (error) {
      // Only a real rejection ends the session, not a stopped backend
      if (error instanceof ApiError && error.status === 401) {
        clearTokens();
        setStatus("out");
      } else {
        setStatus("offline");
      }
    }
  }, []);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- the session lives in localStorage, readable only after mount
    void check();
  }, [check]);

  const accept = (response: AuthResponse) => {
    setTokens(response.tokens);
    setUser(response.user);
    setStatus("in");
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        status,
        login: async (email, password) => accept(await authApi.login(email, password)),
        register: async (name, email, password) =>
          accept(await authApi.register(name, email, password)),
        logout: () => {
          clearTokens();
          setUser(null);
          setStatus("out");
        },
        retry: () => {
          setStatus("loading");
          void check();
        },
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used within an AuthProvider");
  return context;
}
