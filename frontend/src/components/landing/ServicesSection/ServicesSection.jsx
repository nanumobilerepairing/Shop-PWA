import { BatteryCharging, Cpu, Droplets, MonitorSmartphone, Terminal, Volume2 } from "lucide-react";
import { LANDING_SERVICES } from "../../../utils/constants";
import "./ServicesSection.css";

const SERVICE_ICONS = [
  MonitorSmartphone,
  BatteryCharging,
  Cpu,
  Volume2,
  Droplets,
  Terminal,
];

export function ServicesSection() {
  return (
    <section id="services" className="nanu-services">
      <div className="nanu-services__inner">
        <div className="nanu-services__header">
          <span className="nanu-section-tag">What We Repair</span>
          <h2 className="nanu-section-title">Careful Repairs for Every Smartphone Issue</h2>
          <p className="nanu-section-desc">
            From cracked displays and weak batteries to chip-level diagnostics, every device is checked carefully at our bench.
          </p>
        </div>

        <div className="grid-3">
          {LANDING_SERVICES.map((service, idx) => {
            const Icon = SERVICE_ICONS[idx % SERVICE_ICONS.length];
            return (
              <div key={service.title} className="nanu-service-card card">
                <div className="nanu-service-card__icon">
                  <Icon size={22} />
                </div>
                <h3 className="nanu-service-card__title">{service.title}</h3>
                <p className="nanu-service-card__desc">{service.desc}</p>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
