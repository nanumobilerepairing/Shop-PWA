import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Eye, EyeOff, Lock, LogIn, Mail } from "lucide-react";
import toast from "react-hot-toast";
import logoImg from "../../assets/images/logo/nanu-logo.webp";
import { MascotIllustration } from "../../components/mascot/MascotIllustration/MascotIllustration";
import { Input } from "../../components/common/Input/Input";
import { Button } from "../../components/common/Button/Button";
import { useAuth } from "../../hooks/useAuth";
import { extractErrorMessage } from "../../services/apiClient";
import "./LoginPage.css";

export function LoginPage() {
  const navigate = useNavigate();
  const { signIn, authError } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [formError, setFormError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setFormError("");
    if (!email.trim() || !password) {
      setFormError("Please enter both your authorized email and password.");
      return;
    }

    setSubmitting(true);
    try {
      await signIn(email.trim(), password);
      toast.success("Welcome back to Nanu Mobile Repairing!");
      navigate("/dashboard", { replace: true });
    } catch (err) {
      const msg = extractErrorMessage(err, "Invalid email or password.");
      setFormError(msg);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="nanu-login-card card">
      <div className="nanu-login-card__form-side">
        <Link to="/" className="nanu-login-card__brand">
          <img src={logoImg} alt="Nanu Mobile Repairing" className="nanu-login-card__logo" />
          <div>
            <h1 className="nanu-login-card__title">Staff Sign In</h1>
            <p className="nanu-login-card__subtitle">Nanu Mobile Repairing Internal Portal</p>
          </div>
        </Link>

        {(formError || authError) && (
          <div className="nanu-login-alert" role="alert">
            {formError || authError}
          </div>
        )}

        <form onSubmit={handleSubmit} className="nanu-login-form" noValidate>
          <Input
            label="Authorized Email"
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="owner@nanurepair.in"
            autoComplete="email"
            leftIcon={<Mail size={17} />}
          />

          <Input
            label="Password"
            type={showPassword ? "text" : "password"}
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Enter your password"
            autoComplete="current-password"
            leftIcon={<Lock size={17} />}
            rightElement={
              <button
                type="button"
                className="nanu-login-eye-btn"
                onClick={() => setShowPassword((s) => !s)}
                aria-label={showPassword ? "Hide password" : "Show password"}
              >
                {showPassword ? <EyeOff size={17} /> : <Eye size={17} />}
              </button>
            }
          />

          <div className="nanu-login-links">
            <Link to="/forgot-password" className="nanu-login-forgot">
              Forgot password?
            </Link>
          </div>

          <Button type="submit" variant="primary" size="lg" fullWidth loading={submitting} icon={<LogIn size={18} />}>
            Sign In to Dashboard
          </Button>
        </form>

        <div className="nanu-login-footer">
          <Link to="/" className="nanu-login-back">
            ← Back to Public Website
          </Link>
        </div>
      </div>

      <div className="nanu-login-card__visual-side">
        <MascotIllustration pose="welcome" size="lg" alt="Owner welcoming staff" />
        <p className="nanu-login-card__welcome-note">
          Manage customer repairs, advance payments, and service updates effortlessly.
        </p>
      </div>
    </div>
  );
}
