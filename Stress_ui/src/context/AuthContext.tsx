import React, { createContext, useContext, useState, useEffect } from 'react';

export interface User {
  id: string;
  name: string;
  email: string;
  role: string;
  department: string;
}

interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  login: (email: string) => void;
  logout: () => void;
}

const DEFAULT_ADMIN: User = {
  id: 'USR-01',
  name: 'Workspace Admin',
  email: 'admin@company.com',
  role: 'Administrator',
  department: 'Workplace Operations'
};

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(() => {
    const saved = localStorage.getItem('aurapulse_auth');
    if (saved) {
      try { return JSON.parse(saved); } catch { return DEFAULT_ADMIN; }
    }
    return DEFAULT_ADMIN;
  });

  useEffect(() => {
    if (user) {
      localStorage.setItem('aurapulse_auth', JSON.stringify(user));
    } else {
      localStorage.removeItem('aurapulse_auth');
    }
  }, [user]);

  const login = (email: string) => {
    setUser({
      ...DEFAULT_ADMIN,
      email: email || DEFAULT_ADMIN.email
    });
  };

  const logout = () => {
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: !!user,
        login,
        logout
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
