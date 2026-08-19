import React, { createContext, useContext, useState, useEffect } from 'react';
import { User } from '../types';

interface AuthContextType {
  user: User;
  isAuthenticated: boolean;
}

const defaultUser: User = {
  id: 1,
  username: 'demo_user',
  email: 'demo@aura.ai',
  full_name: 'Alex (Primary Operator)',
  is_active: true,
  is_superuser: true,
  created_at: new Date().toISOString()
};

const AuthContext = createContext<AuthContextType>({
  user: defaultUser,
  isAuthenticated: true
});

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user] = useState<User>(defaultUser);

  return (
    <AuthContext.Provider value={{ user, isAuthenticated: true }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
