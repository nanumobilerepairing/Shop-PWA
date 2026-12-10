import { apiClient } from "./apiClient";
import { supabase } from "../lib/supabaseClient";

export const authService = {
  async signIn(email, password) {
    if (!supabase) throw new Error("Supabase authentication is not configured.");
    const { data, error } = await supabase.auth.signInWithPassword({ email, password });
    if (error) throw error;
    return data;
  },

  async signOut() {
    if (!supabase) return;
    await supabase.auth.signOut();
  },

  async sendPasswordReset(email) {
    if (!supabase) throw new Error("Supabase authentication is not configured.");
    const redirectTo = `${window.location.origin}/login`;
    const { error } = await supabase.auth.resetPasswordForEmail(email, { redirectTo });
    if (error) throw error;
  },

  async getMe() {
    const { data } = await apiClient.get("/auth/me");
    return data;
  },
};
