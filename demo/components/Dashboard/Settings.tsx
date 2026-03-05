
import React, { useState, useEffect } from 'react';
import {
  User,
  Lock,
  Bell,
  Moon,
  Globe,
  Shield,
  Save,
  Mail,
  Smartphone,
  Check,
  Camera,
  LogOut
} from 'lucide-react';
import { useTheme } from '../../context/ThemeContext';
import { useLanguage, Language } from '../../context/LanguageContext';

interface SettingsProps {
  currentSessionTimeout: string;
  onUpdateSessionTimeout: (value: string) => void;
}

const Settings: React.FC<SettingsProps> = ({ currentSessionTimeout, onUpdateSessionTimeout }) => {
  const { theme, toggleTheme } = useTheme();
  const { language, setLanguage, t } = useLanguage();
  const [activeTab, setActiveTab] = useState<'account' | 'security' | 'notifications' | 'preferences'>('account');
  const [isLoading, setIsLoading] = useState(false);
  const [showSuccess, setShowSuccess] = useState(false);

  // Local state for language to prevent immediate context update
  const [selectedLanguage, setSelectedLanguage] = useState<Language>(language);

  // Sync local language state if global language changes externally
  useEffect(() => {
    setSelectedLanguage(language);
  }, [language]);

  // Mock State for Form Fields
  const [formData, setFormData] = useState({
    name: 'Dr. Robert Fox',
    email: 'robert.fox@merisewa.com',
    phone: '(225) 555-0118',
    role: 'Chief Surgeon',
    bio: 'Specializing in orthopedic surgery with 15 years of experience.',
    emailNotifications: true,
    pushNotifications: false,
    weeklyDigest: true,
    twoFactor: true,
    sessionTimeout: currentSessionTimeout
  });

  const handleSave = () => {
    setIsLoading(true);
    // Simulate API call
    setTimeout(() => {
      setIsLoading(false);
      setShowSuccess(true);
      setTimeout(() => setShowSuccess(false), 3000);

      // Update session timeout
      onUpdateSessionTimeout(formData.sessionTimeout);

      // Apply Language Change ONLY on Save
      if (selectedLanguage !== language) {
        setLanguage(selectedLanguage);
      }
    }, 1000);
  };

  const ToggleSwitch = ({ checked, onChange }: { checked: boolean; onChange: (checked: boolean) => void }) => (
    <button
      onClick={() => onChange(!checked)}
      className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 ${checked ? 'bg-blue-600' : 'bg-slate-200 dark:bg-slate-700'}`}
    >
      <span className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${checked ? 'translate-x-6' : 'translate-x-1'}`} />
    </button>
  );

  const TabButton = ({ id, label, icon: Icon }: { id: typeof activeTab; label: string; icon: any }) => (
    <button
      onClick={() => setActiveTab(id)}
      className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all font-medium text-sm
        ${activeTab === id
          ? 'bg-blue-50 text-blue-700 dark:bg-blue-900/20 dark:text-blue-400'
          : 'text-slate-600 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-800'
        }
      `}
    >
      <Icon size={18} />
      {t(label)}
    </button>
  );

  // Alphabetically sorted languages for dropdown
  const languageOptions: { value: Language; label: string }[] = [
    { value: 'bn', label: 'Bengali (বাংলা)' },
    { value: 'en', label: 'English (United States)' },
    { value: 'fr', label: 'French (Français)' },
    { value: 'hi', label: 'Hindi (हिन्दी)' },
    { value: 'es', label: 'Spanish (Español)' },
    { value: 'ta', label: 'Tamil (தமிழ்)' },
    { value: 'te', label: 'Telugu (తెలుగు)' },
  ];

  return (
    <div className="max-w-7xl mx-auto p-2">
      <div className="flex flex-col md:flex-row gap-8">

        {/* Sidebar Navigation */}
        <div className="w-full md:w-64 shrink-0 space-y-2">
          <div className="mb-6 px-2">
            <h2 className="text-2xl font-bold text-slate-800 dark:text-white">{t('Settings')}</h2>
            <p className="text-slate-500 dark:text-slate-400 text-sm">Manage your account preferences</p>
          </div>

          <div className="bg-white dark:bg-slate-900 rounded-2xl border border-slate-100 dark:border-slate-800 p-2 shadow-sm">
            <TabButton id="account" label="My Account" icon={User} />
            <TabButton id="security" label="Login & Security" icon={Lock} />
            <TabButton id="notifications" label="Notifications" icon={Bell} />
            <TabButton id="preferences" label="Preferences" icon={Globe} />
          </div>
        </div>

        {/* Content Area */}
        <div className="flex-1">
          <div className="bg-white dark:bg-slate-900 rounded-2xl border border-slate-100 dark:border-slate-800 shadow-sm p-6 md:p-8 min-h-[600px] relative">

            {/* Account Settings */}
            {activeTab === 'account' && (
              <div className="space-y-8 animate-in fade-in slide-in-from-right-4 duration-300">
                <div className="border-b border-slate-100 dark:border-slate-800 pb-6">
                  <h3 className="text-lg font-bold text-slate-800 dark:text-white mb-1">Profile Information</h3>
                  <p className="text-slate-500 dark:text-slate-400 text-sm">Update your photo and personal details.</p>
                </div>

                {/* Avatar */}
                <div className="flex items-center gap-6">
                  <div className="relative group">
                    <img src="https://picsum.photos/200/200?random=10" alt="Profile" className="w-24 h-24 rounded-full object-cover border-4 border-slate-50 dark:border-slate-800" />
                    <button className="absolute bottom-0 right-0 bg-blue-600 text-white p-2 rounded-full shadow-lg hover:bg-blue-700 transition-colors">
                      <Camera size={16} />
                    </button>
                  </div>
                  <div>
                    <h4 className="font-bold text-slate-800 dark:text-white">{formData.name}</h4>
                    <p className="text-slate-500 dark:text-slate-400 text-sm">{formData.role}</p>
                  </div>
                </div>

                {/* Form */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">Full Name</label>
                    <input
                      type="text"
                      value={formData.name}
                      onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                      className="w-full px-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">Email Address</label>
                    <input
                      type="email"
                      value={formData.email}
                      onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                      className="w-full px-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">Phone Number</label>
                    <input
                      type="tel"
                      value={formData.phone}
                      onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                      className="w-full px-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">Role / Title</label>
                    <input
                      type="text"
                      value={formData.role}
                      readOnly
                      className="w-full px-4 py-2.5 bg-slate-100 dark:bg-slate-800/50 border border-slate-200 dark:border-slate-700 rounded-xl text-slate-500 dark:text-slate-400 cursor-not-allowed"
                    />
                  </div>
                  <div className="md:col-span-2">
                    <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">Bio</label>
                    <textarea
                      value={formData.bio}
                      onChange={(e) => setFormData({ ...formData, bio: e.target.value })}
                      rows={4}
                      className="w-full px-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white resize-none"
                    />
                  </div>
                </div>
              </div>
            )}

            {/* Security Settings */}
            {activeTab === 'security' && (
              <div className="space-y-8 animate-in fade-in slide-in-from-right-4 duration-300">
                <div className="border-b border-slate-100 dark:border-slate-800 pb-6">
                  <h3 className="text-lg font-bold text-slate-800 dark:text-white mb-1">Login & Security</h3>
                  <p className="text-slate-500 dark:text-slate-400 text-sm">Manage your password and security preferences.</p>
                </div>

                <div className="space-y-6">
                  <div className="flex items-center justify-between p-4 bg-slate-50 dark:bg-slate-800 rounded-xl border border-slate-100 dark:border-slate-700">
                    <div className="flex items-center gap-4">
                      <div className="bg-blue-100 dark:bg-blue-900/30 p-2.5 rounded-lg text-blue-600 dark:text-blue-400">
                        <Lock size={20} />
                      </div>
                      <div>
                        <p className="font-semibold text-slate-800 dark:text-white">Password</p>
                        <p className="text-sm text-slate-500 dark:text-slate-400">Last changed 3 months ago</p>
                      </div>
                    </div>
                    <button className="px-4 py-2 text-sm font-medium text-slate-600 dark:text-slate-300 bg-white dark:bg-slate-700 border border-slate-200 dark:border-slate-600 rounded-lg hover:bg-slate-50 dark:hover:bg-slate-600 transition-colors">
                      Change
                    </button>
                  </div>

                  <div className="flex items-center justify-between p-4 bg-slate-50 dark:bg-slate-800 rounded-xl border border-slate-100 dark:border-slate-700">
                    <div className="flex items-center gap-4">
                      <div className="bg-green-100 dark:bg-green-900/30 p-2.5 rounded-lg text-green-600 dark:text-green-400">
                        <Shield size={20} />
                      </div>
                      <div>
                        <p className="font-semibold text-slate-800 dark:text-white">Two-Factor Authentication</p>
                        <p className="text-sm text-slate-500 dark:text-slate-400">Add an extra layer of security to your account</p>
                      </div>
                    </div>
                    <ToggleSwitch
                      checked={formData.twoFactor}
                      onChange={(val) => setFormData({ ...formData, twoFactor: val })}
                    />
                  </div>

                  <div className="border-t border-slate-100 dark:border-slate-800 pt-6">
                    <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">Auto-Logout Session Timeout</label>
                    <select
                      value={formData.sessionTimeout}
                      onChange={(e) => setFormData({ ...formData, sessionTimeout: e.target.value })}
                      className="w-full md:w-1/2 px-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white"
                    >
                      <option value="15">15 Minutes (Recommended)</option>
                      <option value="30">30 Minutes</option>
                      <option value="60">1 Hour</option>
                      <option value="never">Never (Not Recommended)</option>
                    </select>
                  </div>
                </div>
              </div>
            )}

            {/* Notifications Settings */}
            {activeTab === 'notifications' && (
              <div className="space-y-8 animate-in fade-in slide-in-from-right-4 duration-300">
                <div className="border-b border-slate-100 dark:border-slate-800 pb-6">
                  <h3 className="text-lg font-bold text-slate-800 dark:text-white mb-1">Notification Preferences</h3>
                  <p className="text-slate-500 dark:text-slate-400 text-sm">Choose how and when you want to be notified.</p>
                </div>

                <div className="space-y-6">
                  <div className="flex items-start gap-4">
                    <div className="bg-purple-100 dark:bg-purple-900/30 p-2.5 rounded-lg text-purple-600 dark:text-purple-400 mt-1">
                      <Mail size={20} />
                    </div>
                    <div className="flex-1">
                      <div className="flex items-center justify-between mb-2">
                        <p className="font-semibold text-slate-800 dark:text-white">Email Notifications</p>
                        <ToggleSwitch
                          checked={formData.emailNotifications}
                          onChange={(val) => setFormData({ ...formData, emailNotifications: val })}
                        />
                      </div>
                      <p className="text-sm text-slate-500 dark:text-slate-400 mb-4">Receive emails about appointment reminders, patient updates, and system alerts.</p>
                    </div>
                  </div>

                  <div className="h-px bg-slate-100 dark:bg-slate-800" />

                  <div className="flex items-start gap-4">
                    <div className="bg-blue-100 dark:bg-blue-900/30 p-2.5 rounded-lg text-blue-600 dark:text-blue-400 mt-1">
                      <Smartphone size={20} />
                    </div>
                    <div className="flex-1">
                      <div className="flex items-center justify-between mb-2">
                        <p className="font-semibold text-slate-800 dark:text-white">Push Notifications</p>
                        <ToggleSwitch
                          checked={formData.pushNotifications}
                          onChange={(val) => setFormData({ ...formData, pushNotifications: val })}
                        />
                      </div>
                      <p className="text-sm text-slate-500 dark:text-slate-400">Receive real-time push notifications on your mobile device and desktop.</p>
                    </div>
                  </div>

                  <div className="h-px bg-slate-100 dark:bg-slate-800" />

                  <div className="flex items-start gap-4">
                    <div className="bg-orange-100 dark:bg-orange-900/30 p-2.5 rounded-lg text-orange-600 dark:text-orange-400 mt-1">
                      <Bell size={20} />
                    </div>
                    <div className="flex-1">
                      <div className="flex items-center justify-between mb-2">
                        <p className="font-semibold text-slate-800 dark:text-white">Weekly Digest</p>
                        <ToggleSwitch
                          checked={formData.weeklyDigest}
                          onChange={(val) => setFormData({ ...formData, weeklyDigest: val })}
                        />
                      </div>
                      <p className="text-sm text-slate-500 dark:text-slate-400">Get a weekly summary of your patient statistics and department performance.</p>
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* Preferences */}
            {activeTab === 'preferences' && (
              <div className="space-y-8 animate-in fade-in slide-in-from-right-4 duration-300">
                <div className="border-b border-slate-100 dark:border-slate-800 pb-6">
                  <h3 className="text-lg font-bold text-slate-800 dark:text-white mb-1">System Preferences</h3>
                  <p className="text-slate-500 dark:text-slate-400 text-sm">Customize the look and feel of your dashboard.</p>
                </div>

                <div className="space-y-6">
                  <div className="flex items-center justify-between p-4 bg-slate-50 dark:bg-slate-800 rounded-xl border border-slate-100 dark:border-slate-700">
                    <div className="flex items-center gap-4">
                      <div className="bg-slate-200 dark:bg-slate-700 p-2.5 rounded-lg text-slate-700 dark:text-slate-200">
                        <Moon size={20} />
                      </div>
                      <div>
                        <p className="font-semibold text-slate-800 dark:text-white">Dark Mode</p>
                        <p className="text-sm text-slate-500 dark:text-slate-400">Switch between light and dark themes</p>
                      </div>
                    </div>
                    <ToggleSwitch checked={theme === 'dark'} onChange={toggleTheme} />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">Language</label>
                    <select
                      value={selectedLanguage}
                      onChange={(e) => setSelectedLanguage(e.target.value as Language)}
                      className="w-full px-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white"
                    >
                      {languageOptions.map((opt) => (
                        <option key={opt.value} value={opt.value}>{opt.label}</option>
                      ))}
                    </select>
                    <p className="mt-2 text-xs text-slate-500 dark:text-slate-400">
                      Note: Language changes will be applied after saving.
                    </p>
                  </div>

                  <div>
                     <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">Time Zone</label>
                     <select className="w-full px-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white">
                       <option>Central Time (CT) - Chicago</option>
                       <option>Eastern Time (ET) - New York</option>
                       <option>Greenwich Mean Time (GMT) - London</option>
                       <option>India Standard Time (IST) - New Delhi</option>
                       <option>Pacific Time (PT) - Los Angeles</option>
                     </select>
                </div>
              </div>
              </div>
            )}

          {/* Sticky Save Button Area */}
          <div className="absolute bottom-6 right-6 md:right-8">
            {showSuccess && (
              <span className="inline-flex items-center gap-2 text-green-600 dark:text-green-400 text-sm font-medium mr-4 animate-in fade-in slide-in-from-bottom-2">
                <Check size={16} /> Changes Saved!
              </span>
            )}
            <button
              onClick={handleSave}
              disabled={isLoading}
              className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-xl font-bold shadow-lg shadow-blue-200 dark:shadow-none transition-all flex items-center gap-2 disabled:opacity-70 disabled:cursor-not-allowed"
            >
              {isLoading ? (
                <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
              ) : (
                <>
                  <Save size={18} /> {t('Save Changes')}
                </>
              )}
            </button>
          </div>

        </div>
      </div>
    </div>
    </div >
  );
};

export default Settings;
