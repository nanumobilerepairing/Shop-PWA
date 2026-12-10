import { Link } from "react-router-dom";
import logoImg from "../../../assets/images/logo/nanu-logo.webp";
import { SHOP_INFO } from "../../../utils/constants";
import "./Footer.css";

export function Footer() {
  return (
    <footer className="nanu-footer">
      <div className="nanu-footer__inner">
        <div className="nanu-footer__brand">
          <img src={logoImg} alt="Nanu Mobile Repairing" className="nanu-footer__logo" />
          <div>
            <div className="nanu-footer__name">{SHOP_INFO.name}</div>
            <div className="nanu-footer__tagline">{SHOP_INFO.tagline}</div>
          </div>
        </div>

        <div className="nanu-footer__meta">
          <p>{SHOP_INFO.address}</p>
          <p>Phone: {SHOP_INFO.phone} • Email: {SHOP_INFO.email}</p>
        </div>

        <div className="nanu-footer__links">
          <a href="#services">Services</a>
          <a href="#contact">Contact</a>
          <a href={SHOP_INFO.instagramUrl} target="_blank" rel="noreferrer">
            Instagram
          </a>
          <Link to="/login">Staff Login</Link>
        </div>
      </div>
      <div className="nanu-footer__bottom">
        © {new Date().getFullYear()} {SHOP_INFO.name}. All rights reserved.
      </div>
    </footer>
  );
}
