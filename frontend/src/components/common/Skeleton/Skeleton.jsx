import "./Skeleton.css";

export function Skeleton({ width = "100%", height = 20, radius = "var(--radius-sm)", className = "" }) {
  return (
    <div
      className={`nanu-skeleton ${className}`.trim()}
      style={{ width, height: typeof height === "number" ? `${height}px` : height, borderRadius: radius }}
      aria-hidden="true"
    />
  );
}
