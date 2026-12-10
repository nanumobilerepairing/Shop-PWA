import { HeroSection } from "../../components/landing/HeroSection/HeroSection";
import { ServicesSection } from "../../components/landing/ServicesSection/ServicesSection";
import { ShopInformation } from "../../components/landing/ShopInformation/ShopInformation";
import { Footer } from "../../components/landing/Footer/Footer";
import "./LandingPage.css";

export function LandingPage() {
  return (
    <div className="nanu-landing-page">
      <HeroSection />
      <ServicesSection />
      <ShopInformation />
      <Footer />
    </div>
  );
}
