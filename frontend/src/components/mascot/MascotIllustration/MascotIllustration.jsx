import defaultMascot from "../../../assets/images/mascot/owner-default.webp";
import welcomeMascot from "../../../assets/images/mascot/owner-welcome.webp";
import standingMascot from "../../../assets/images/mascot/owner-standing.webp";
import repairingMascot from "../../../assets/images/mascot/owner-repairing.webp";
import "./MascotIllustration.css";

const POSE_SRC = {
  default: defaultMascot,
  welcome: welcomeMascot,
  standing: standingMascot,
  repairing: repairingMascot,
};

export function MascotIllustration({
  pose = "default",
  size = "md",
  alt = "Nanu Mobile Repairing Owner Illustration",
  className = "",
}) {
  const src = POSE_SRC[pose] || defaultMascot;
  return (
    <img
      src={src}
      alt={alt}
      loading={pose === "repairing" ? "eager" : "lazy"}
      className={`nanu-mascot nanu-mascot--${size} ${className}`.trim()}
    />
  );
}
