import logoImg from "../../../assets/images/logo/nanu-logo.webp";
import "./Loader.css";

export function Loader({ label = "Loading...", fullScreen = false }) {
  return (
    <div className={`nanu-loader ${fullScreen ? "nanu-loader--full" : ""}`} role="status" aria-live="polite">
      <div className="nanu-loader__ring-wrap">
        <div className="nanu-loader__ring" />
        <img src={logoImg} alt="Nanu Mobile Repairing" className="nanu-loader__logo" />
      </div>
      <p className="nanu-loader__text">{label}</p>
    </div>
  );
}
