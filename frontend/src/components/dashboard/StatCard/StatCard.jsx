import { motion } from "motion/react";
import { useReducedMotion } from "../../../hooks/useReducedMotion";
import "./StatCard.css";

export function StatCard({ title, value, icon: Icon, tone = "primary", hint, onClick }) {
  const reducedMotion = useReducedMotion();

  return (
    <motion.div
      initial={reducedMotion ? false : { opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25 }}
      className={`nanu-stat-card card ${onClick ? "is-clickable" : ""}`}
      onClick={onClick}
    >
      <div className="nanu-stat-card__top">
        <span className="nanu-stat-card__label">{title}</span>
        {Icon && (
          <span className={`nanu-stat-card__icon nanu-stat-card__icon--${tone}`}>
            <Icon size={18} />
          </span>
        )}
      </div>
      <div className="nanu-stat-card__value tabular-nums">{value}</div>
      {hint && <div className="nanu-stat-card__hint">{hint}</div>}
    </motion.div>
  );
}
