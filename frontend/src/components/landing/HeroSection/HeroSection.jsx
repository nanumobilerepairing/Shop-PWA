import { Link } from "react-router-dom";
import { ArrowRight, Clock, LogIn, MapPin, Phone } from "lucide-react";
import { SHOP_INFO } from "../../../utils/constants";
import { AnimatedMascot } from "../../mascot/AnimatedMascot/AnimatedMascot";
import { InstallPrompt } from "../../pwa/InstallPrompt/InstallPrompt";
import { Button } from "../../common/Button/Button";
import "./HeroSection.css";

export function HeroSection() {
  return (
    <section className="nanu-hero">
      <div className="nanu-hero__inner">
        <div className="nanu-hero__copy">
          <span className="nanu-hero__eyebrow">Lal Bangla, Kanpur • Mobile Repair Specialists</span>
          <h1 className="nanu-hero__title">
            Fixing Phones, <span className="nanu-hero__title-line">Restoring Trust</span>
          </h1>
          <p className="nanu-hero__subtitle">{SHOP_INFO.subheadline}</p>

          <div className="nanu-hero__ctas">
            <Link to="/login">
              <Button variant="primary" size="lg" icon={<LogIn size={18} />}>
                Staff Portal Login
              </Button>
            </Link>
            <a href="#services">
              <Button variant="secondary" size="lg" icon={<ArrowRight size={18} />}>
                Explore Services
              </Button>
            </a>
            <InstallPrompt />
          </div>

          <div className="nanu-hero__trust">
            <div className="nanu-hero__trust-item">
              <MapPin size={16} />
              <span>Charari, Lal Bangla, Kanpur</span>
            </div>
            <div className="nanu-hero__trust-item">
              <Phone size={16} />
              <a href={`tel:${SHOP_INFO.phone.replace(/\s+/g, "")}`}>{SHOP_INFO.phone}</a>
            </div>
            <div className="nanu-hero__trust-item">
              <Clock size={16} />
              <span>Daily • 10:30 AM – 9:30 PM</span>
            </div>
          </div>
        </div>

        <div className="nanu-hero__visual">
          <AnimatedMascot />
        </div>
      </div>
    </section>
  );
}
