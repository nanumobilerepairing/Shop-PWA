import { useState } from "react";
import { Link } from "react-router-dom";
import { ArrowLeft, Mail, Send } from "lucide-react";
import toast from "react-hot-toast";
import logoImg from "../../assets/images/logo/nanu-logo.webp";
import { Input } from "../../components/common/Input/Input";
import { Button } from "../../components/common/Button/Button";
import { authService } from "../../services/authService";
import { extractErrorMessage } from "../../services/apiClient";
import "./ForgotPasswordPage.css";

export function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [sending, setSending] = useState(false);
  const [sent, setSent] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    if (!email.trim()) {
      setError("Enter your authorized staff email address.");
      return;
    }
    setSending(true);
    try {
      await authService.sendPasswordReset(email.trim());
      setSent(true);
      toast.success("Password reset link sent if the email is authorized.");
    } catch (err) {
      setError(extractErrorMessage(err, "Unable to send password reset email."));
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="nanu-forgot-card card">
      <img src={logoImg} alt="Nanu Mobile Repairing" className="nanu-forgot-card__logo" />
      <h1 className="nanu-forgot-card__title">Reset Staff Password</h1>
      <p className="nanu-forgot-card__desc">
        Enter your registered staff email address to receive a secure password recovery link.
      </p>

      {error && (
        <div className="nanu-forgot-alert" role="alert">
          {error}
        </div>
      )}

      {sent ? (
        <div className="nanu-forgot-success">
          Check your inbox for the reset link. Once updated, return to the login page.
        </div>
      ) : (
        <form onSubmit={handleSubmit} className="nanu-forgot-form">
          <Input
            label="Authorized Email"
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="owner@nanurepair.in"
            leftIcon={<Mail size={17} />}
          />
          <Button type="submit" variant="primary" fullWidth loading={sending} icon={<Send size={16} />}>
            Send Recovery Link
          </Button>
        </form>
      )}

      <Link to="/login" className="nanu-forgot-back">
        <ArrowLeft size={16} />
        <span>Back to Staff Login</span>
      </Link>
    </div>
  );
}
