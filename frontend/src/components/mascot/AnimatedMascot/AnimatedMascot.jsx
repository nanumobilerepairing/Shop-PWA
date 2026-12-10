import { motion } from "motion/react";
import { BatteryCharging, Cpu, Smartphone, Wrench } from "lucide-react";
import { useReducedMotion } from "../../../hooks/useReducedMotion";
import repairingMascot from "../../../assets/images/mascot/owner-repairing.webp";
import "./AnimatedMascot.css";

export function AnimatedMascot() {
  const reducedMotion = useReducedMotion();

  return (
    <div className="nanu-hero-scene">
      <div className="nanu-hero-scene__blob" aria-hidden="true" />
      <div
        className={`nanu-hero-scene__lamp-glow ${!reducedMotion ? "anim-lamp-glow" : ""}`}
        aria-hidden="true"
      />

      <motion.div
        className="nanu-hero-scene__badge nanu-hero-scene__badge--top"
        animate={reducedMotion ? undefined : { y: [0, -7, 0] }}
        transition={{ duration: 5.2, repeat: Infinity, ease: "easeInOut" }}
        aria-hidden="true"
      >
        <Wrench size={16} />
        <span>Precision Care</span>
      </motion.div>

      <motion.div
        className="nanu-hero-scene__badge nanu-hero-scene__badge--left"
        animate={reducedMotion ? undefined : { y: [0, 6, 0] }}
        transition={{ duration: 6.2, repeat: Infinity, ease: "easeInOut", delay: 0.6 }}
        aria-hidden="true"
      >
        <Cpu size={16} />
        <span>Board Diagnosis</span>
      </motion.div>

      <motion.div
        className="nanu-hero-scene__badge nanu-hero-scene__badge--bottom"
        animate={reducedMotion ? undefined : { y: [0, -5, 0] }}
        transition={{ duration: 5.8, repeat: Infinity, ease: "easeInOut", delay: 1.1 }}
        aria-hidden="true"
      >
        <BatteryCharging size={16} />
        <span>Battery & Display</span>
      </motion.div>

      <motion.div
        className="nanu-hero-scene__badge nanu-hero-scene__badge--right"
        animate={reducedMotion ? undefined : { opacity: [0.82, 1, 0.82] }}
        transition={{ duration: 4.2, repeat: Infinity, ease: "easeInOut" }}
        aria-hidden="true"
      >
        <Smartphone size={16} />
        <span className="nanu-hero-scene__status-dot" />
        <span>Careful Testing</span>
      </motion.div>

      <motion.div
        className="nanu-hero-scene__art-wrap"
        initial={reducedMotion ? false : { opacity: 0, scale: 0.96, y: 12 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        transition={{ duration: 0.55, ease: [0.22, 1, 0.36, 1] }}
      >
        <motion.img
          src={repairingMascot}
          alt="Nanu Mobile Repairing owner repairing a smartphone at the workbench"
          className="nanu-hero-scene__image"
          animate={reducedMotion ? undefined : { y: [0, -4, 0] }}
          transition={{ duration: 6.5, repeat: Infinity, ease: "easeInOut" }}
        />
      </motion.div>
    </div>
  );
}
