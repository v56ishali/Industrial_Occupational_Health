import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Shield, ArrowRight, Lock, Mail, Activity, CheckCircle2 } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export const Login: React.FC = () => {
  const { login } = useAuth();
  const navigate = useNavigate();

  const [email, setEmail] = useState('admin@company.com');
  const [password, setPassword] = useState('••••••••••••');
  const [rememberMe, setRememberMe] = useState(true);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    login(email);
    navigate('/');
  };

  return (
    <div className="min-h-screen bg-slate-900 flex flex-col md:flex-row antialiased text-slate-100">
      {/* Left Branding Panel */}
      <div className="md:w-1/2 bg-gradient-to-br from-slate-950 via-slate-900 to-teal-950 p-8 sm:p-12 lg:p-16 flex flex-col justify-between border-r border-slate-800">
        <div>
          {/* Minimal Logo */}
          <div className="flex items-center gap-2.5">
            <div className="w-10 h-10 rounded-xl bg-teal-600 flex items-center justify-center text-white shadow-md">
              <Activity className="w-5 h-5" />
            </div>
            <div>
              <h1 className="text-xl font-bold tracking-tight text-white">
                AuraPulse
              </h1>
              <p className="text-xs text-slate-400 font-medium">
                Workplace Wellness & Monitoring Platform
              </p>
            </div>
          </div>

          {/* Description */}
          <div className="mt-12 space-y-5 max-w-lg">
            <h2 className="text-2xl sm:text-3xl font-bold text-white tracking-tight leading-tight">
              Enterprise non-contact workplace wellness and stress indicator monitoring.
            </h2>
            <p className="text-xs sm:text-sm text-slate-300 leading-relaxed">
              Real-time multi-camera office stream processing for physiological and behavioral wellness indicators.
            </p>

            <div className="space-y-2.5 pt-2 text-xs text-slate-300">
              <div className="flex items-center gap-2.5">
                <CheckCircle2 className="w-4 h-4 text-teal-400 shrink-0" />
                <span>Multi-camera video stream monitoring</span>
              </div>
              <div className="flex items-center gap-2.5">
                <CheckCircle2 className="w-4 h-4 text-teal-400 shrink-0" />
                <span>In-memory optical processing • Zero raw video storage</span>
              </div>
              <div className="flex items-center gap-2.5">
                <CheckCircle2 className="w-4 h-4 text-teal-400 shrink-0" />
                <span>Transparent model explainability breakdown</span>
              </div>
            </div>
          </div>
        </div>

        {/* Non-Medical Notice */}
        <div className="mt-12 pt-6 border-t border-slate-800 text-xs text-slate-400 space-y-1">
          <div className="flex items-center gap-1.5 font-semibold text-slate-300">
            <Shield className="w-4 h-4 text-teal-400" />
            <span>Workplace Monitoring Notice</span>
          </div>
          <p className="text-[11px] leading-relaxed text-slate-400">
            This system provides research and workplace wellness indicators based on visual, behavioral, and physiological signals. It is not a medical diagnosis.
          </p>
        </div>
      </div>

      {/* Right Login Form */}
      <div className="md:w-1/2 bg-slate-50 text-slate-900 p-8 sm:p-12 lg:p-16 flex flex-col justify-center items-center">
        <div className="w-full max-w-sm space-y-6">
          <div>
            <h3 className="text-xl font-bold tracking-tight text-slate-900">Sign in</h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Enter your organization credentials to access the console
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4 text-xs">
            <div>
              <label className="font-semibold text-slate-700 block mb-1">Email Address</label>
              <div className="relative">
                <Mail className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full pl-9 pr-3 py-2 bg-white border border-slate-300 rounded-lg focus:outline-hidden focus:border-teal-600 text-slate-900"
                  placeholder="admin@company.com"
                />
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between mb-1">
                <label className="font-semibold text-slate-700">Password</label>
                <a href="#forgot" className="text-teal-600 hover:text-teal-700 font-medium">
                  Forgot?
                </a>
              </div>
              <div className="relative">
                <Lock className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full pl-9 pr-3 py-2 bg-white border border-slate-300 rounded-lg focus:outline-hidden focus:border-teal-600 text-slate-900"
                  placeholder="••••••••••••"
                />
              </div>
            </div>

            <div className="flex items-center justify-between pt-1">
              <label className="flex items-center gap-2 cursor-pointer text-slate-600">
                <input
                  type="checkbox"
                  checked={rememberMe}
                  onChange={(e) => setRememberMe(e.target.checked)}
                  className="rounded border-slate-300 text-teal-600 focus:ring-teal-500"
                />
                <span>Remember workstation</span>
              </label>
            </div>

            <button
              type="submit"
              className="w-full py-2.5 px-4 bg-teal-600 hover:bg-teal-700 text-white font-semibold rounded-lg shadow-xs flex items-center justify-center gap-1.5 transition-colors"
            >
              <span>Sign In</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          </form>

          <div className="pt-4 border-t border-slate-200 text-center text-[11px] text-slate-400">
            Workplace Wellness Intelligence Platform
          </div>
        </div>
      </div>
    </div>
  );
};
