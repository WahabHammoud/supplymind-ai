import type { AppProps } from 'next/app';
import { useEffect, useState } from 'react';
import { useThemeStore } from '../store/themeStore';
import '../globals.css';

function MyApp({ Component, pageProps }: AppProps) {
  const { setTheme } = useThemeStore();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    // Mark as mounted after client-side hydration
    setMounted(true);
    // Initialize theme on app load
    setTheme('system');
  }, [setTheme]);

  // Prevent hydration mismatch by rendering nothing until mounted
  if (!mounted) {
    return null;
  }

  return <Component {...pageProps} />;
}

export default MyApp;
