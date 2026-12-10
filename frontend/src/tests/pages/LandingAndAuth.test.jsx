import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { AuthContext } from "../../context/AuthContext";
import { ThemeProvider } from "../../context/ThemeContext";
import { LandingPage } from "../../pages/LandingPage/LandingPage";
import { ProtectedRoute } from "../../routes/ProtectedRoute";

describe("Landing page & ProtectedRoute", () => {
  it("renders Nanu Mobile Repairing public shop info without private records", () => {
    render(
      <ThemeProvider>
        <AuthContext.Provider value={{ isAuthenticated: false, loading: false }}>
          <MemoryRouter>
            <LandingPage />
          </MemoryRouter>
        </AuthContext.Provider>
      </ThemeProvider>
    );

    expect(screen.getByRole("heading", { name: /Fixing Phones,\s*Restoring Trust/i })).toBeInTheDocument();
    expect(screen.getAllByText(/98\/A, Charari, Lal Bangla/).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/088080 90800/).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/10:30 AM – 9:30 PM/).length).toBe(2);
    expect(screen.queryByText(/Monday:\s*Closed/i)).not.toBeInTheDocument();
    expect(screen.getAllByText(/nanumobilerepairing@gmail\.com/i).length).toBeGreaterThan(0);
    const instaLinks = screen.getAllByRole("link", { name: /Instagram/i });
    expect(instaLinks[0]).toHaveAttribute("href", "https://www.instagram.com/nanu_mobile_repairing/");
    const mapsLink = screen.getByRole("link", { name: /Open in Google Maps/i });
    expect(mapsLink).toHaveAttribute("href", "https://maps.app.goo.gl/BNeHvCUpd4PBkbok6");
    expect(screen.queryByText(/Balance Due/i)).not.toBeInTheDocument();
  });

  it("redirects unauthenticated users from protected dashboard to login", () => {
    render(
      <AuthContext.Provider value={{ isAuthenticated: false, loading: false }}>
        <MemoryRouter initialEntries={["/dashboard"]}>
          <Routes>
            <Route element={<ProtectedRoute />}>
              <Route path="/dashboard" element={<div>Secret Dashboard</div>} />
            </Route>
            <Route path="/login" element={<div>Login Page</div>} />
          </Routes>
        </MemoryRouter>
      </AuthContext.Provider>
    );

    expect(screen.getByText("Login Page")).toBeInTheDocument();
    expect(screen.queryByText("Secret Dashboard")).not.toBeInTheDocument();
  });
});
