import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import toast from "react-hot-toast";
import { registerSW } from "virtual:pwa-register";
import "./styles/global.css";
import { App } from "./App";

const updateSW = registerSW({
  onNeedRefresh() {
    toast(
      (t) => (
        <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
          <span>A new version of Nanu Mobile Repairing is ready.</span>
          <button
            type="button"
            onClick={() => {
              updateSW(true);
              toast.dismiss(t.id);
            }}
            style={{
              background: "#F5B82E",
              color: "#0D0D0D",
              border: "none",
              borderRadius: "8px",
              padding: "6px 10px",
              fontWeight: 700,
            }}
          >
            Update
          </button>
        </div>
      ),
      { duration: 10_000 }
    );
  },
});

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <App />
  </StrictMode>
);
