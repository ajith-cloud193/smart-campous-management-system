import React, { createContext, useContext, useEffect, useState } from 'react';

interface ThemeContextValue {
  theme: 'dark' | 'light';
  reducedMotion: boolean;
  enable3D: boolean;
  webGLSupported: boolean;
  toggleTheme: () => void;
  setThemeMode: (mode: 'dark' | 'light') => void;
  toggleReducedMotion: () => void;
  setReducedMotionMode: (val: boolean) => void;
  toggle3D: () => void;
}

const ThemeContext = createContext<ThemeContextValue | undefined>(undefined);

function detectWebGL(): boolean {
  try {
    const canvas = document.createElement('canvas');
    return !!(window.WebGLRenderingContext && (canvas.getContext('webgl') || canvas.getContext('experimental-webgl')));
  } catch {
    return false;
  }
}

export const ThemeProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [theme, setTheme] = useState<'dark' | 'light'>(() => {
    const saved = localStorage.getItem('sc_theme');
    return saved === 'light' ? 'light' : 'dark';
  });

  const [reducedMotion, setReducedMotion] = useState<boolean>(() => {
    const saved = localStorage.getItem('sc_reduced_motion');
    if (saved !== null) return saved === 'true';
    return typeof window !== 'undefined' && window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  });

  const [webGLSupported] = useState<boolean>(() => detectWebGL());
  const [enable3D, setEnable3D] = useState<boolean>(() => {
    const saved = localStorage.getItem('sc_enable_3d');
    return saved !== null ? saved === 'true' : true;
  });

  useEffect(() => {
    const root = document.documentElement;
    if (theme === 'dark') {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }
    localStorage.setItem('sc_theme', theme);
  }, [theme]);

  useEffect(() => {
    const root = document.documentElement;
    if (reducedMotion) {
      root.classList.add('reduced-motion');
    } else {
      root.classList.remove('reduced-motion');
    }
    localStorage.setItem('sc_reduced_motion', String(reducedMotion));
  }, [reducedMotion]);

  useEffect(() => {
    localStorage.setItem('sc_enable_3d', String(enable3D));
  }, [enable3D]);

  const toggleTheme = () => setTheme((prev) => (prev === 'dark' ? 'light' : 'dark'));
  const toggleReducedMotion = () => setReducedMotion((prev) => !prev);
  const toggle3D = () => setEnable3D((prev) => !prev);

  return (
    <ThemeContext.Provider
      value={{
        theme,
        reducedMotion,
        enable3D: enable3D && webGLSupported && !reducedMotion,
        webGLSupported,
        toggleTheme,
        setThemeMode: setTheme,
        toggleReducedMotion,
        setReducedMotionMode: setReducedMotion,
        toggle3D,
      }}
    >
      {children}
    </ThemeContext.Provider>
  );
};

export function useTheme() {
  const ctx = useContext(ThemeContext);
  if (!ctx) throw new Error('useTheme must be used within ThemeProvider');
  return ctx;
}
