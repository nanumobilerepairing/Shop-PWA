import { CheckCircle2, Clock, ExternalLink, Instagram, Mail, MapPin, Phone } from "lucide-react";
import { SHOP_INFO, SUPPORTED_BRANDS_PREVIEW } from "../../../utils/constants";
import { MascotIllustration } from "../../mascot/MascotIllustration/MascotIllustration";
import { Button } from "../../common/Button/Button";
import "./ShopInformation.css";

const WHY_POINTS = [
  "Clear diagnosis before repair work begins.",
  "Transparent repair estimates and advance payment tracking.",
  "Structured repair records linked to your phone and IMEI.",
  "Personal attention from our local Kanpur repair workshop.",
];

export function ShopInformation() {
  return (
    <>
      <section id="brands" className="nanu-brands">
        <div className="nanu-brands__inner card">
          <div className="nanu-brands__head">
            <span className="nanu-section-tag">Supported Brands</span>
            <h2 className="nanu-section-title">We Service Popular Smartphones & Feature Phones</h2>
          </div>
          <div className="nanu-brands__pills">
            {SUPPORTED_BRANDS_PREVIEW.map((brand) => (
              <span key={brand} className="nanu-brand-pill">
                {brand}
              </span>
            ))}
            <span className="nanu-brand-pill nanu-brand-pill--accent">& More</span>
          </div>
        </div>
      </section>

      <section id="about" className="nanu-about">
        <div className="nanu-about__inner">
          <div className="nanu-about__visual">
            <MascotIllustration pose="standing" size="lg" alt="Nanu Mobile Repairing Owner" />
          </div>
          <div className="nanu-about__content">
            <span className="nanu-section-tag">About Nanu Mobile Repairing</span>
            <h2 className="nanu-section-title">Honest Service You Can Walk In and Trust</h2>
            <p className="nanu-about__text">
              Located in Lal Bangla, Kanpur, Nanu Mobile Repairing focuses on dependable everyday phone repairs—combining
              hands-on technical care with clear communication from drop-off to delivery.
            </p>
            <ul className="nanu-about__list">
              {WHY_POINTS.map((point) => (
                <li key={point} className="nanu-about__list-item">
                  <CheckCircle2 size={18} />
                  <span>{point}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </section>

      <section id="contact" className="nanu-contact">
        <div className="nanu-contact__inner">
          <div className="nanu-contact__card card">
            <div className="nanu-contact__info">
              <span className="nanu-section-tag">Visit Us</span>
              <h2 className="nanu-section-title">Shop Location & Hours</h2>

              <div className="nanu-contact__rows">
                <div className="nanu-contact__row">
                  <MapPin size={19} />
                  <div>
                    <strong>Address</strong>
                    <p>{SHOP_INFO.address}</p>
                  </div>
                </div>
                <div className="nanu-contact__row">
                  <Phone size={19} />
                  <div>
                    <strong>Phone</strong>
                    <p>
                      <a href={`tel:${SHOP_INFO.phone.replace(/\s+/g, "")}`}>{SHOP_INFO.phone}</a>
                    </p>
                  </div>
                </div>
                <div className="nanu-contact__row">
                  <Mail size={19} />
                  <div>
                    <strong>Email</strong>
                    <p>
                      <a href={`mailto:${SHOP_INFO.email}`}>{SHOP_INFO.email}</a>
                    </p>
                  </div>
                </div>
                <div className="nanu-contact__row">
                  <Clock size={19} />
                  <div>
                    <strong>Opening Hours</strong>
                    {SHOP_INFO.hours.map((h) => (
                      <p key={h.day}>
                        {h.day}: {h.time}
                      </p>
                    ))}
                  </div>
                </div>
              </div>

              <div className="nanu-contact__actions">
                <a href={SHOP_INFO.mapsUrl} target="_blank" rel="noreferrer">
                  <Button variant="primary" icon={<ExternalLink size={16} />}>
                    Open in Google Maps
                  </Button>
                </a>
                <a href={`tel:${SHOP_INFO.phone.replace(/\s+/g, "")}`}>
                  <Button variant="secondary" icon={<Phone size={16} />}>
                    Call Shop
                  </Button>
                </a>
                <a href={SHOP_INFO.instagramUrl} target="_blank" rel="noreferrer">
                  <Button variant="secondary" icon={<Instagram size={16} />}>
                    Instagram
                  </Button>
                </a>
                <a href={`mailto:${SHOP_INFO.email}`}>
                  <Button variant="secondary" icon={<Mail size={16} />}>
                    Email Us
                  </Button>
                </a>
              </div>
            </div>

            <div className="nanu-contact__mascot">
              <MascotIllustration pose="default" size="md" alt="Owner thumbs up" />
            </div>
          </div>
        </div>
      </section>
    </>
  );
}
