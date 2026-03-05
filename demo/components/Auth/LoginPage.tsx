
import React, { useState } from 'react';
import { Activity, Mail, Lock, Eye, EyeOff, Check, ArrowRight, ShieldCheck, Moon, Sun, ArrowLeft, KeyRound, AlertCircle } from 'lucide-react';
import { useTheme } from '../../context/ThemeContext';

interface LoginPageProps {
  onLogin: () => void;
}

type AuthMode = 'signin' | 'signup' | 'forgot';

const LoginPage: React.FC<LoginPageProps> = ({ onLogin }) => {
  const [authMode, setAuthMode] = useState<AuthMode>('signin');
  const [showPassword, setShowPassword] = useState(false);
  const [password, setPassword] = useState('');
  const [passwordError, setPasswordError] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [captchaChecked, setCaptchaChecked] = useState(false);
  const [captchaError, setCaptchaError] = useState(false);
  const [rememberMe, setRememberMe] = useState(false);
  const { theme, toggleTheme } = useTheme();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    
    // Password Validation
    if (authMode !== 'forgot') {
      const hasUpperCase = /[A-Z]/.test(password);
      const hasLowerCase = /[a-z]/.test(password);
      const hasNumber = /[0-9]/.test(password);
      const hasSpecialChar = /[!@#$%^&*(),.?":{}|<>]/.test(password);

      if (password.length < 8) {
        setPasswordError('Password must be at least 8 characters long.');
        return;
      }
      if (!hasUpperCase) {
        setPasswordError('Password must contain at least one uppercase letter.');
        return;
      }
      if (!hasLowerCase) {
        setPasswordError('Password must contain at least one lowercase letter.');
        return;
      }
      if (!hasNumber) {
         setPasswordError('Password must contain at least one number.');
         return;
      }
      if (!hasSpecialChar) {
        setPasswordError('Password must contain at least one special character (!@#$...).');
        return;
      }
    }

    if (!captchaChecked) {
      setCaptchaError(true);
      return;
    }
    
    setIsLoading(true);
    // Simulate network request
    setTimeout(() => {
      setIsLoading(false);
      if (authMode === 'forgot') {
        alert("If an account exists for this email, a recovery link has been sent.");
        setAuthMode('signin');
      } else {
        if (authMode === 'signin') {
          if (rememberMe) {
            // Set 30-day expiration
            const expiry = new Date().getTime() + 30 * 24 * 60 * 60 * 1000;
            localStorage.setItem('meri_sewa_is_authenticated', 'true');
            localStorage.setItem('meri_sewa_auth_expiry', expiry.toString());
            // Clear session storage to avoid conflicts
            sessionStorage.removeItem('meri_sewa_is_authenticated');
          } else {
            // Session only (cleared on browser close)
            sessionStorage.setItem('meri_sewa_is_authenticated', 'true');
            // Clear persistent storage
            localStorage.removeItem('meri_sewa_is_authenticated');
            localStorage.removeItem('meri_sewa_auth_expiry');
          }
        }
        onLogin();
      }
    }, 1500);
  };

  const getWelcomeTitle = () => {
    switch (authMode) {
      case 'signup': return 'Join the Future of Healthcare.';
      case 'forgot': return 'Secure Account Recovery.';
      default: return 'Welcome Back to Your Workspace.';
    }
  };

  const getFormTitle = () => {
    switch (authMode) {
      case 'signup': return 'Create Account';
      case 'forgot': return 'Reset Password';
      default: return 'Sign In';
    }
  };

  const getFormDescription = () => {
    switch (authMode) {
      case 'signup': return 'Get started with your free 14-day trial.';
      case 'forgot': return 'Enter your email to receive recovery instructions.';
      default: return 'Enter your credentials to access your account.';
    }
  };

  const getButtonText = () => {
    switch (authMode) {
      case 'signup': return 'Create Account';
      case 'forgot': return 'Send Recovery Link';
      default: return 'Sign In';
    }
  };

  const switchMode = (mode: AuthMode) => {
    setAuthMode(mode);
    setCaptchaChecked(false);
    setCaptchaError(false);
    setPasswordError('');
  };

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 flex items-center justify-center p-4 transition-colors duration-300">
      
      {/* Absolute Toggle Button for Login Page */}
      <button 
        onClick={toggleTheme}
        className="absolute top-6 right-6 p-3 bg-white dark:bg-slate-800 rounded-full shadow-lg text-slate-500 dark:text-slate-400 hover:text-blue-600 dark:hover:text-blue-400 transition-all"
      >
        {theme === 'light' ? <Moon size={20} /> : <Sun size={20} />}
      </button>

      <div className="max-w-5xl w-full bg-white dark:bg-slate-900 rounded-3xl shadow-2xl overflow-hidden flex flex-col md:flex-row min-h-[600px] transition-colors duration-300">
        
        {/* Left Side - Visual */}
        <div className="md:w-1/2 bg-gradient-to-br from-blue-600 to-indigo-700 p-12 text-white flex flex-col justify-between relative overflow-hidden">
          {/* Decorative Circles */}
          <div className="absolute top-0 left-0 w-64 h-64 bg-white/10 rounded-full -translate-x-1/2 -translate-y-1/2 blur-3xl"></div>
          <div className="absolute bottom-0 right-0 w-80 h-80 bg-blue-500/30 rounded-full translate-x-1/3 translate-y-1/3 blur-3xl"></div>

          <div className="relative z-10">
            <div className="flex items-center gap-3 mb-8">
              <div className="bg-white/20 p-2 rounded-xl backdrop-blur-sm">
                <Activity size={32} className="text-white" />
              </div>
              <span className="text-2xl font-bold tracking-tight">Meri Sewa</span>
            </div>
            
            <h1 className="text-4xl font-bold mb-6 leading-tight">
              {getWelcomeTitle()}
            </h1>
            <p className="text-blue-100 text-lg leading-relaxed max-w-sm">
              Streamline hospital operations, manage patient care, and access real-time analytics in one unified platform.
            </p>
          </div>

          <div className="relative z-10 mt-12 space-y-4">
             <div className="flex items-center gap-4 bg-white/10 p-4 rounded-xl backdrop-blur-sm border border-white/10">
               <ShieldCheck size={24} className="text-green-300" />
               <div>
                 <p className="font-bold">HIPAA Compliant</p>
                 <p className="text-xs text-blue-100">Enterprise-grade security & privacy.</p>
               </div>
             </div>
          </div>
        </div>

        {/* Right Side - Form */}
        <div className="md:w-1/2 p-8 md:p-12 flex flex-col justify-center bg-white dark:bg-slate-900 transition-colors duration-300">
          <div className="max-w-md mx-auto w-full">
            <h2 className="text-3xl font-bold text-slate-800 dark:text-white mb-2">
              {getFormTitle()}
            </h2>
            <p className="text-slate-500 dark:text-slate-400 mb-8">
              {getFormDescription()}
            </p>

            <form onSubmit={handleSubmit} className="space-y-5">
              {authMode === 'signup' && (
                <div className="space-y-1">
                  <label className="text-sm font-semibold text-slate-700 dark:text-slate-300">Full Name</label>
                  <div className="relative">
                    <input 
                      type="text" 
                      placeholder="e.g. Dr. Robert Fox"
                      className="w-full pl-4 pr-4 py-3 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-500 focus:bg-white dark:focus:bg-slate-800 transition-all text-slate-800 dark:text-white placeholder:text-slate-400"
                      required
                    />
                  </div>
                </div>
              )}

              <div className="space-y-1">
                <label className="text-sm font-semibold text-slate-700 dark:text-slate-300">Email Address</label>
                <div className="relative">
                  <Mail className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-400" size={18} />
                  <input 
                    type="email" 
                    placeholder="name@hospital.com"
                    className="w-full pl-11 pr-4 py-3 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-500 focus:bg-white dark:focus:bg-slate-800 transition-all text-slate-800 dark:text-white placeholder:text-slate-400"
                    required
                  />
                </div>
              </div>

              {authMode !== 'forgot' && (
                <div className="space-y-1">
                  <div className="flex justify-between items-center">
                    <label className="text-sm font-semibold text-slate-700 dark:text-slate-300">Password</label>
                    {authMode === 'signin' && (
                      <button 
                        type="button" 
                        onClick={() => switchMode('forgot')}
                        className="text-sm text-blue-600 hover:text-blue-700 dark:text-blue-400 dark:hover:text-blue-300 font-medium"
                      >
                        Forgot Password?
                      </button>
                    )}
                  </div>
                  <div className="relative">
                    <Lock className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-400" size={18} />
                    <input 
                      type={showPassword ? "text" : "password"}
                      placeholder="••••••••"
                      value={password}
                      onChange={(e) => {
                        setPassword(e.target.value);
                        if (passwordError) setPasswordError('');
                      }}
                      className={`w-full pl-11 pr-12 py-3 bg-slate-50 dark:bg-slate-800 border ${passwordError ? 'border-red-500' : 'border-slate-200 dark:border-slate-700'} rounded-xl focus:outline-none focus:border-blue-500 focus:bg-white dark:focus:bg-slate-800 transition-all text-slate-800 dark:text-white placeholder:text-slate-400`}
                      required
                    />
                    <button 
                      type="button"
                      onClick={() => setShowPassword(!showPassword)}
                      className="absolute right-4 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600 dark:hover:text-slate-200"
                    >
                      {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                    </button>
                  </div>
                  {passwordError && (
                    <p className="text-xs text-red-500 font-medium mt-1 animate-in slide-in-from-top-1">
                      {passwordError}
                    </p>
                  )}
                </div>
              )}

              {/* Captcha & Remember Me */}
              <div className="flex flex-col gap-4">
                 <div>
                   <div 
                     className={`flex items-center gap-3 p-3 rounded-xl cursor-pointer transition-all w-max border select-none ${
                        captchaError 
                          ? 'bg-red-50 border-red-300 dark:bg-red-900/10 dark:border-red-800' 
                          : 'bg-slate-50 border-slate-200 dark:bg-slate-800 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-750'
                     }`}
                     onClick={() => {
                       setCaptchaChecked(!captchaChecked);
                       if (!captchaChecked) setCaptchaError(false);
                     }}
                   >
                      <div className={`w-6 h-6 rounded border flex items-center justify-center transition-all ${captchaChecked ? 'bg-green-500 border-green-500' : 'bg-white dark:bg-slate-700 border-slate-300 dark:border-slate-600'}`}>
                        {captchaChecked && <Check size={16} className="text-white" />}
                      </div>
                      <span className="text-sm text-slate-600 dark:text-slate-300 font-medium">I'm not a robot</span>
                      <img src="https://www.gstatic.com/recaptcha/api2/logo_48.png" alt="captcha" className="h-10 w-10 opacity-90 ml-2" />
                   </div>
                   {captchaError && (
                     <p className="text-xs text-red-500 font-medium mt-2 flex items-center gap-1.5 animate-in slide-in-from-top-1">
                       <AlertCircle size={14} /> Please verify you are human
                     </p>
                   )}
                 </div>

                 {authMode === 'signin' && (
                    <label className="flex items-center gap-2 cursor-pointer w-max">
                      <input 
                        type="checkbox" 
                        checked={rememberMe}
                        onChange={(e) => setRememberMe(e.target.checked)}
                        className="rounded border-slate-300 text-blue-600 focus:ring-blue-500 w-4 h-4 dark:bg-slate-800 dark:border-slate-600" 
                      />
                      <span className="text-sm text-slate-600 dark:text-slate-400">Remember me for 30 days</span>
                    </label>
                 )}
              </div>

              <button 
                type="submit"
                disabled={isLoading}
                className="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-3.5 rounded-xl shadow-lg shadow-blue-200 dark:shadow-none transition-all flex items-center justify-center gap-2 disabled:opacity-70 disabled:cursor-not-allowed mt-4"
              >
                {isLoading ? (
                  <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                ) : (
                  <>
                    {authMode === 'forgot' ? <KeyRound size={20} /> : null}
                    {getButtonText()} 
                    {authMode !== 'forgot' && <ArrowRight size={20} />}
                  </>
                )}
              </button>
            </form>

            <div className="mt-8 text-center">
              {authMode === 'forgot' ? (
                <button 
                  onClick={() => switchMode('signin')}
                  className="flex items-center justify-center gap-2 text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-slate-200 transition-colors mx-auto text-sm font-medium"
                >
                  <ArrowLeft size={16} /> Back to Sign In
                </button>
              ) : (
                <p className="text-slate-500 dark:text-slate-400 text-sm">
                  {authMode === 'signin' ? "Don't have an account yet?" : "Already have an account?"}{' '}
                  <button 
                    onClick={() => switchMode(authMode === 'signin' ? 'signup' : 'signin')}
                    className="text-blue-600 dark:text-blue-400 font-bold hover:underline"
                  >
                    {authMode === 'signin' ? 'Sign Up' : 'Log In'}
                  </button>
                </p>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default LoginPage;
