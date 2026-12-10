import { createContext, useCallback, useEffect, useState } from "react";
import toast from "react-hot-toast";
import { queryClient } from "../lib/queryClient";
import { supabase } from "../lib/supabaseClient";
import { authService } from "../services/authService";
import { extractErrorMessage } from "../services/apiClient";

export const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [session, setSession] = useState(null);
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [authError, setAuthError] = useState(null);

  const loadProfile = useCallback(async (activeSession) => {
    if (!activeSession) {
      setProfile(null);
      setLoading(false);
      return;
    }
    try {
      const me = await authService.getMe();
      setProfile(me);
      setAuthError(null);
    } catch (err) {
      setProfile(null);
      const status = err?.response?.status;
      if (status === 401 || status === 403) {
        setAuthError(extractErrorMessage(err, "Your staff account is not authorized."));
        await authService.signOut();
      } else {
        setAuthError(extractErrorMessage(err, "Unable to verify staff profile right now."));
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    let mounted = true;
    if (!supabase) {
      setLoading(false);
      return () => {};
    }

    supabase.auth.getSession().then(({ data }) => {
      if (!mounted) return;
      setSession(data.session || null);
      loadProfile(data.session || null);
    });

    const { data: listener } = supabase.auth.onAuthStateChange((_event, nextSession) => {
      if (!mounted) return;
      setSession(nextSession || null);
      if (nextSession) {
        loadProfile(nextSession);
      } else {
        setProfile(null);
        queryClient.clear();
        setLoading(false);
      }
    });

    const handleExpired = () => {
      toast.error("Your session has expired. Please sign in again.");
      setSession(null);
      setProfile(null);
      queryClient.clear();
      authService.signOut();
    };
    window.addEventListener("nanu:session-expired", handleExpired);

    return () => {
      mounted = false;
      listener?.subscription?.unsubscribe();
      window.removeEventListener("nanu:session-expired", handleExpired);
    };
  }, [loadProfile]);

  const signIn = useCallback(
    async (email, password) => {
      setAuthError(null);
      const result = await authService.signIn(email, password);
      setSession(result.session);
      const me = await authService.getMe();
      setProfile(me);
      return me;
    },
    []
  );

  const signOut = useCallback(async () => {
    await authService.signOut();
    setSession(null);
    setProfile(null);
    queryClient.clear();
  }, []);

  const value = {
    session,
    profile,
    role: profile?.role?.toLowerCase() || null,
    isAuthenticated: Boolean(session && profile),
    loading,
    authError,
    signIn,
    signOut,
    refreshProfile: () => loadProfile(session),
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
