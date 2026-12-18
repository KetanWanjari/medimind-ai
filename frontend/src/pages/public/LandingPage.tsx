/** Landing page */
import { Link } from 'react-router-dom';
import {
  Stethoscope,
  HeartPulse,
  Brain,
  Shield,
  Users,
  Smartphone,
  ArrowRight,
  CheckCircle,
  Zap,
  Database,
  Clock,
  Globe,
} from 'lucide-react';

const features = [
  {
    icon: Stethoscope,
    title: 'Patient Management',
    description: 'Complete patient profiles with medical history, allergies, medications, and vital signs tracking.',
  },
  {
    icon: HeartPulse,
    title: 'Health Monitoring',
    description: 'Real-time vital signs recording, trend analysis, and automated alerts for abnormal readings.',
  },
  {
    icon: Brain,
    title: 'AI-Powered Insights',
    description: 'Explainable AI for health risk assessment, trend detection, and clinical decision support.',
  },
  {
    icon: Shield,
    title: 'Secure & Compliant',
    description: 'HIPAA-ready security with role-based access, audit logging, and encrypted data storage.',
  },
  {
    icon: Users,
    title: 'Multi-Role Platform',
    description: 'Tailored dashboards for patients, doctors, nurses, and administrators with appropriate permissions.',
  },
  {
    icon: Smartphone,
    title: 'Responsive Design',
    description: 'Works seamlessly on desktop, tablet, and mobile devices for care on the go.',
  },
];

const stats = [
  { value: '99.9%', label: 'Uptime SLA' },
  { value: '256-bit', label: 'Encryption' },
  { value: 'HIPAA', label: 'Compliant' },
  { value: '24/7', label: 'Support' },
];

const roles = [
  {
    icon: HeartPulse,
    title: 'Patients',
    description: 'Access health records, book appointments, view insights, and communicate with care team.',
    features: ['Medical history', 'Appointments', 'Health insights', 'Documents', 'Notifications'],
  },
  {
    icon: Stethoscope,
    title: 'Doctors',
    description: 'Manage patient care, clinical notes, prescriptions, and appointments efficiently.',
    features: ['Patient directory', 'Clinical records', 'Prescriptions', 'Appointments', 'AI assistance'],
  },
  {
    icon: Users,
    title: 'Nurses',
    description: 'Record vital signs, nursing assessments, and medication administration with timestamps.',
    features: ['Vital signs', 'Assessments', 'Med administration', 'Patient monitoring', 'Escalations'],
  },
  {
    icon: Shield,
    title: 'Administrators',
    description: 'Oversee system operations, user management, audit logs, and system analytics.',
    features: ['User management', 'Staff management', 'Audit logs', 'System stats', 'Settings'],
  },
];

export function LandingPage() {
  return (
    <div className="min-h-screen bg-white">
      {/* Hero Section */}
      <section className="relative overflow-hidden bg-gradient-to-b from-primary-50 via-white to-teal-50">
        <div className="absolute inset-0 bg-[url('/grid.svg')] opacity-5" />
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 lg:py-32">
          <div className="max-w-3xl">
            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-primary-100 text-primary-700 text-sm font-medium mb-6 animate-fade-in">
              <Zap className="w-4 h-4" />
              <span>AI-Powered Healthcare Platform</span>
            </div>
            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold text-gray-900 tracking-tight mb-6 animate-slide-in">
              Modern Healthcare{' '}
              <span className="text-primary-600">Management</span>
              {' '}Powered by AI
            </h1>
            <p className="text-lg sm:text-xl text-gray-600 mb-8 max-w-2xl animate-slide-in" style={{ animationDelay: '100ms' }}>
              Streamline patient care with intelligent automation, secure data management, and actionable health insights.
              Built for healthcare professionals who demand excellence.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 animate-slide-in" style={{ animationDelay: '200ms' }}>
              <Link to="/register" className="btn-primary btn-lg text-center">
                Start Free Trial
                <ArrowRight className="w-4 h-4" />
              </Link>
              <Link to="/login" className="btn-outline btn-lg text-center">
                Sign In
              </Link>
            </div>
          </div>
        </div>

        {/* Stats bar */}
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-20">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
            {stats.map((stat, i) => (
              <div key={stat.label} className="text-center p-6 bg-white/80 backdrop-blur-sm rounded-xl border border-gray-200 animate-slide-in" style={{ animationDelay: `${300 + i * 100}ms` }}>
                <div className="text-3xl sm:text-4xl font-bold text-primary-600 mb-1">{stat.value}</div>
                <div className="text-sm text-gray-600">{stat.label}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 lg:py-32 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-3xl mx-auto mb-16">
            <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
              Everything You Need for Modern Healthcare
            </h2>
            <p className="text-lg text-gray-600">
              Comprehensive features designed for healthcare providers, patients, and administrators.
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature, i) => (
              <div key={feature.title} className="card-hover card p-6 animate-slide-in" style={{ animationDelay: `${i * 100}ms` }}>
                <div className="w-12 h-12 rounded-xl bg-primary-100 flex items-center justify-center mb-4">
                  <feature.icon className="w-6 h-6 text-primary-600" />
                </div>
                <h3 className="text-xl font-semibold text-gray-900 mb-2">{feature.title}</h3>
                <p className="text-gray-600">{feature.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Role-based dashboards */}
      <section className="py-20 lg:py-32 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-3xl mx-auto mb-16">
            <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
              Tailored Experience for Every Role
            </h2>
            <p className="text-lg text-gray-600">
              Each user gets a personalized dashboard with the tools and information they need most.
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
            {roles.map((role, i) => (
              <div key={role.title} className="card-hover card p-6 h-full animate-slide-in" style={{ animationDelay: `${i * 100}ms` }}>
                <div className="w-12 h-12 rounded-xl bg-teal-100 flex items-center justify-center mb-4">
                  <role.icon className="w-6 h-6 text-teal-600" />
                </div>
                <h3 className="text-xl font-semibold text-gray-900 mb-2">{role.title}</h3>
                <p className="text-gray-600 mb-4">{role.description}</p>
                <ul className="space-y-2">
                  {role.features.map((feature) => (
                    <li key={feature} className="flex items-center gap-2 text-sm text-gray-600">
                      <CheckCircle className="w-4 h-4 text-teal-500 flex-shrink-0" />
                      {feature}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Security & Compliance */}
      <section className="py-20 lg:py-32 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            <div>
              <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-6">
                Security & Compliance Built In
              </h2>
              <p className="text-lg text-gray-600 mb-8">
                We take data protection seriously. Our platform is designed with healthcare-grade security
                from the ground up, ensuring patient data remains confidential and compliant.
              </p>
              <div className="space-y-4">
                {[
                  { icon: Shield, title: 'HIPAA Compliant', desc: 'Designed to meet HIPAA requirements for PHI protection' },
                  { icon: Database, title: 'Encrypted Storage', desc: 'AES-256 encryption at rest, TLS 1.3 in transit' },
                  { icon: Clock, title: 'Audit Logging', desc: 'Comprehensive audit trails for all system activities' },
                  { icon: Globe, title: 'Role-Based Access', desc: 'Granular permissions with object-level authorization' },
                ].map((item, i) => (
                  <div key={item.title} className="flex items-start gap-4 animate-slide-in" style={{ animationDelay: `${i * 100}ms` }}>
                    <div className="w-10 h-10 rounded-lg bg-primary-100 flex items-center justify-center flex-shrink-0">
                      <item.icon className="w-5 h-5 text-primary-600" />
                    </div>
                    <div>
                      <h4 className="font-semibold text-gray-900">{item.title}</h4>
                      <p className="text-sm text-gray-600">{item.desc}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
            <div className="bg-gradient-to-br from-primary-600 to-teal-600 rounded-2xl p-8 lg:p-12 text-white">
              <div className="max-w-md">
                <h3 className="text-2xl font-bold mb-4">Ready to Transform Your Practice?</h3>
                <p className="text-primary-100 mb-6">
                  Join thousands of healthcare providers using MediMind AI to deliver better patient care.
                </p>
                <Link to="/register" className="btn-lg bg-white text-primary-600 hover:bg-primary-50 w-full text-center">
                  Get Started Free
                </Link>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-gray-900">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
            Start Your Free Trial Today
          </h2>
          <p className="text-gray-300 mb-8 max-w-2xl mx-auto">
            No credit card required. Full access to all features for 14 days.
          </p>
          <Link to="/register" className="btn-primary btn-lg px-10">
            Create Your Account
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid md:grid-cols-4 gap-8 mb-8">
            <div>
              <div className="flex items-center gap-2 mb-4">
                <div className="w-8 h-8 rounded-lg bg-primary-600 flex items-center justify-center">
                  <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                  </svg>
                </div>
                <span className="text-xl font-bold text-gray-900">MediMind AI</span>
              </div>
              <p className="text-gray-600 text-sm">
                AI-powered healthcare management platform for modern medical practices.
              </p>
            </div>
            <div>
              <h4 className="font-semibold text-gray-900 mb-4">Product</h4>
              <ul className="space-y-2 text-sm text-gray-600">
                <li><Link to="/features" className="hover:text-primary-600">Features</Link></li>
                <li><Link to="/pricing" className="hover:text-primary-600">Pricing</Link></li>
                <li><Link to="/docs" className="hover:text-primary-600">Documentation</Link></li>
                <li><Link to="/api" className="hover:text-primary-600">API Reference</Link></li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold text-gray-900 mb-4">Company</h4>
              <ul className="space-y-2 text-sm text-gray-600">
                <li><Link to="/about" className="hover:text-primary-600">About Us</Link></li>
                <li><Link to="/blog" className="hover:text-primary-600">Blog</Link></li>
                <li><Link to="/careers" className="hover:text-primary-600">Careers</Link></li>
                <li><Link to="/contact" className="hover:text-primary-600">Contact</Link></li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold text-gray-900 mb-4">Legal</h4>
              <ul className="space-y-2 text-sm text-gray-600">
                <li><Link to="/privacy" className="hover:text-primary-600">Privacy Policy</Link></li>
                <li><Link to="/terms" className="hover:text-primary-600">Terms of Service</Link></li>
                <li><Link to="/security" className="hover:text-primary-600">Security</Link></li>
                <li><Link to="/compliance" className="hover:text-primary-600">Compliance</Link></li>
              </ul>
            </div>
          </div>
          <div className="pt-8 border-t border-gray-200 flex flex-col md:flex-row items-center justify-between gap-4">
            <p className="text-sm text-gray-500">
              © {new Date().getFullYear()} MediMind AI. All rights reserved.
            </p>
            <div className="flex items-center gap-6">
              <a href="#" className="text-gray-400 hover:text-gray-600" aria-label="Twitter">
                <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24"><path d="M23 3a10.9 10.9 0 01-3.14 1.53 4.48 4.48 0 00-7.86 3v1A10.66 10.66 0 013 4s-4 9 5 13a11.64 11.64 0 01-7 2c9 5 20 0 20-11.5a4.5 4.5 0 00-.08-.83A7.72 7.72 0 0023 3z"/></svg>
              </a>
              <a href="#" className="text-gray-400 hover:text-gray-600" aria-label="LinkedIn">
                <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24"><path d="M16 8a6 6 0 016 6v7h-4v-7a2 2 0 00-2-2 2 2 0 00-2 2v7h-4v-7a6 6 0 016-6zM2 9h4v12H2zM4 6a2 2 0 100-4 2 2 0 000 4z"/></svg>
              </a>
              <a href="#" className="text-gray-400 hover:text-gray-600" aria-label="GitHub">
                <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24"><path d="M12 0C5.374 0 0 5.373 0 12c0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23A11.509 11.509 0 0112 5.803c1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576C20.566 21.797 24 17.3 24 12c0-6.627-5.373-12-12-12z"/></svg>
              </a>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}