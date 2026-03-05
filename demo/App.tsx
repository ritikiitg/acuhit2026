
import React, { useState, useEffect, useCallback, useRef, useMemo } from 'react';
import Sidebar from './components/Layout/Sidebar';
import { StatMetric, ActiveTab, ChartDataPoint, DepartmentData, Patient, Doctor, Notification } from './types';
import StatCard from './components/Dashboard/StatCard';
import { PatientOverviewChart, DepartmentDonutChart } from './components/Dashboard/Charts';
import { Search, Bell, Menu, Plus, Filter, MoreVertical, Sparkles, Moon, Sun, User, Settings as SettingsIcon, HelpCircle, LogOut, Check, X, AlertCircle, CheckCircle } from 'lucide-react';
import AIAssistantModal from './components/Dashboard/AIAssistantModal';
import Prescriptions from './components/Dashboard/Prescriptions';
import Patients from './components/Dashboard/Patients';
import Appointments from './components/Dashboard/Appointments';
import Messages from './components/Dashboard/Messages';
import Doctors from './components/Dashboard/Doctors';
import Pharmacy from './components/Dashboard/Pharmacy';
import Settings from './components/Dashboard/Settings';
import LoginPage from './components/Auth/LoginPage';
import { useTheme } from './context/ThemeContext';
import { useLanguage } from './context/LanguageContext';

// Mock Data
const MOCK_STATS: StatMetric[] = [
  { title: 'Total Doctors', value: '580', trend: 24, trendLabel: 'vs last month', iconName: 'users', color: 'blue' },
  { title: 'Appointments', value: '15,140', trend: 3.5, trendLabel: 'vs last month', iconName: 'calendar', color: 'purple' },
  { title: 'Room Availability', value: '124', trend: -12, trendLabel: 'vs last month', iconName: 'bed', color: 'orange' },
  { title: 'Revenue (Daily)', value: '₹23,804', trend: 8.2, trendLabel: 'vs yesterday', iconName: 'activity', color: 'green' },
];

const WEEKLY_DATA: ChartDataPoint[] = [
  { name: 'Mon', inpatient: 400, outpatient: 240 },
  { name: 'Tue', inpatient: 300, outpatient: 139 },
  { name: 'Wed', inpatient: 200, outpatient: 980 },
  { name: 'Thu', inpatient: 278, outpatient: 390 },
  { name: 'Fri', inpatient: 189, outpatient: 480 },
  { name: 'Sat', inpatient: 239, outpatient: 380 },
  { name: 'Sun', inpatient: 349, outpatient: 430 },
];

const DEPARTMENT_DATA: DepartmentData[] = [
  { name: 'Dental', value: 120, color: '#3b82f6' },
  { name: 'Cardiology', value: 300, color: '#8b5cf6' },
  { name: 'Neurology', value: 165, color: '#f59e0b' },
  { name: 'Surgery', value: 210, color: '#10b981' },
];

const RECENT_PATIENTS: Patient[] = [
  { id: '1', name: 'Jane Cooper', diagnosis: 'Migraine', status: 'On Treatment', admissionDate: 'Mar 22, 2025', doctor: 'Dr. Esther', imgUrl: 'https://picsum.photos/40/40?random=1' },
  { id: '2', name: 'Guy Hawkins', diagnosis: 'Fracture', status: 'Admitted', admissionDate: 'Mar 21, 2025', doctor: 'Dr. Albert', imgUrl: 'https://picsum.photos/40/40?random=2' },
  { id: '3', name: 'Robert Fox', diagnosis: 'Dengue', status: 'Recovered', admissionDate: 'Mar 20, 2025', doctor: 'Dr. Flores', imgUrl: 'https://picsum.photos/40/40?random=3' },
];

const AVAILABLE_DOCTORS: Doctor[] = [
  { id: '1', name: 'Dr. Esther Howard', specialty: 'Orthopedic', status: 'Available', imgUrl: 'https://picsum.photos/40/40?random=4' },
  { id: '2', name: 'Dr. Albert Flores', specialty: 'Cardiologist', status: 'In Surgery', imgUrl: 'https://picsum.photos/40/40?random=5' },
  { id: '3', name: 'Dr. Cameron Will', specialty: 'Neurologist', status: 'On Leave', imgUrl: 'https://picsum.photos/40/40?random=6' },
];

const MOCK_NOTIFICATIONS: Notification[] = [
  { id: '1', title: 'Emergency Alert', message: 'ICU Bed capacity reached 95%.', time: '10 min ago', type: 'alert', read: false },
  { id: '2', title: 'Lab Results', message: 'Blood work for Patient PT-2025-001 is ready.', time: '1 hour ago', type: 'success', read: false },
  { id: '3', title: 'System Update', message: 'Scheduled maintenance at 02:00 AM.', time: '5 hours ago', type: 'info', read: true },
];

// Default: 15 minutes
const DEFAULT_TIMEOUT_MS = 15 * 60 * 1000;

const App: React.FC = () => {
  const [isAuthenticated, setIsAuthenticated] = useState(() => {
    // Check Session Storage first (Transient)
    if (sessionStorage.getItem('meri_sewa_is_authenticated') === 'true') {
      return true;
    }

    // Check Local Storage (Persistent)
    const isAuth = localStorage.getItem('meri_sewa_is_authenticated') === 'true';
    const expiry = localStorage.getItem('meri_sewa_auth_expiry');
    
    if (isAuth && expiry) {
      const now = new Date().getTime();
      if (now > parseInt(expiry)) {
        // Expired
        localStorage.removeItem('meri_sewa_is_authenticated');
        localStorage.removeItem('meri_sewa_auth_expiry');
        return false;
      }
      return true;
    }
    
    // Fallback for indefinite persistence if no expiry set (legacy)
    if (isAuth) return true;

    return false;
  });

  const [activeTab, setActiveTab] = useState<ActiveTab>(ActiveTab.DASHBOARD);
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [isSidebarCollapsed, setIsSidebarCollapsed] = useState(false);
  const [isAIModalOpen, setIsAIModalOpen] = useState(false);
  
  // Session Timeout State (in ms). -1 indicates "never".
  const [sessionTimeout, setSessionTimeout] = useState<number>(DEFAULT_TIMEOUT_MS);
  const [timeLeft, setTimeLeft] = useState(sessionTimeout);
  
  // Dashboard State
  const [timeRange, setTimeRange] = useState('Last 7 days');
  
  // Header Dropdown States
  const [isProfileOpen, setIsProfileOpen] = useState(false);
  const [isNotificationsOpen, setIsNotificationsOpen] = useState(false);
  const [notifications, setNotifications] = useState<Notification[]>(MOCK_NOTIFICATIONS);
  
  const lastActivityRef = useRef(Date.now());
  const profileRef = useRef<HTMLDivElement>(null);
  const notificationRef = useRef<HTMLDivElement>(null);
  const { theme, toggleTheme } = useTheme();
  const { t } = useLanguage();

  const handleLogin = () => {
    setIsAuthenticated(true);
    lastActivityRef.current = Date.now();
    setTimeLeft(sessionTimeout === -1 ? Infinity : sessionTimeout);
  };

  const handleLogout = useCallback(() => {
    localStorage.removeItem('meri_sewa_is_authenticated');
    localStorage.removeItem('meri_sewa_auth_expiry');
    sessionStorage.removeItem('meri_sewa_is_authenticated');
    setIsAuthenticated(false);
    setActiveTab(ActiveTab.DASHBOARD);
  }, []);

  // Update session timeout from settings
  const handleSessionTimeoutUpdate = (value: string) => {
    if (value === 'never') {
      setSessionTimeout(-1);
      setTimeLeft(Infinity);
    } else {
      const ms = parseInt(value) * 60 * 1000;
      setSessionTimeout(ms);
      setTimeLeft(ms);
      lastActivityRef.current = Date.now(); // Reset activity timer
    }
  };

  // Click Outside Handlers for Dropdowns
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (profileRef.current && !profileRef.current.contains(event.target as Node)) {
        setIsProfileOpen(false);
      }
      if (notificationRef.current && !notificationRef.current.contains(event.target as Node)) {
        setIsNotificationsOpen(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Notification Handlers
  const unreadCount = notifications.filter(n => !n.read).length;

  const markAllAsRead = () => {
    setNotifications(prev => prev.map(n => ({ ...n, read: true })));
  };

  const clearNotifications = () => {
    setNotifications([]);
  };

  const getNotificationIcon = (type: string) => {
    switch(type) {
      case 'alert': return <AlertCircle size={16} className="text-red-500" />;
      case 'success': return <CheckCircle size={16} className="text-green-500" />;
      default: return <Bell size={16} className="text-blue-500" />;
    }
  };

  // Generate Chart Data based on Time Range
  const chartData = useMemo(() => {
    if (timeRange === 'This Month') {
      const now = new Date();
      const daysInMonth = new Date(now.getFullYear(), now.getMonth() + 1, 0).getDate();
      return Array.from({ length: daysInMonth }, (_, i) => ({
        name: (i + 1).toString(),
        inpatient: Math.floor(Math.random() * 500) + 100,
        outpatient: Math.floor(Math.random() * 500) + 200,
      }));
    } 
    
    if (timeRange === 'This Year') {
      const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
      return months.map(month => ({
        name: month,
        inpatient: Math.floor(Math.random() * 3000) + 1000,
        outpatient: Math.floor(Math.random() * 4000) + 1500,
      }));
    }

    return WEEKLY_DATA;
  }, [timeRange]);

  // Activity Monitor for Security Timeout with Visual Timer
  useEffect(() => {
    if (!isAuthenticated) return;

    // If timeout is set to "Never", skip interval
    if (sessionTimeout === -1) {
      setTimeLeft(Infinity);
      return;
    }

    const checkActivity = () => {
      const now = Date.now();
      const timeElapsed = now - lastActivityRef.current;
      const remaining = sessionTimeout - timeElapsed;

      if (remaining <= 0) {
        handleLogout();
        alert("For your security, your session has expired.");
      } else {
        setTimeLeft(remaining);
      }
    };

    const intervalId = setInterval(checkActivity, 1000);

    const resetTimer = () => {
      lastActivityRef.current = Date.now();
    };

    // Track user interactions
    const events = ['mousedown', 'mousemove', 'keydown', 'scroll', 'touchstart'];
    events.forEach(event => window.addEventListener(event, resetTimer));

    // Cleanup
    return () => {
      clearInterval(intervalId);
      events.forEach(event => window.removeEventListener(event, resetTimer));
    };
  }, [isAuthenticated, handleLogout, sessionTimeout]); // Added sessionTimeout dependency

  if (!isAuthenticated) {
    return <LoginPage onLogin={handleLogin} />;
  }

  return (
    <div className="flex h-screen bg-slate-50 dark:bg-slate-950 text-slate-800 dark:text-slate-100 overflow-hidden font-sans transition-colors duration-300">
      {/* Sidebar */}
      <Sidebar 
        activeTab={activeTab} 
        setActiveTab={setActiveTab} 
        isOpen={isSidebarOpen}
        onLogout={handleLogout}
        timeLeft={timeLeft}
        isCollapsed={isSidebarCollapsed}
        toggleCollapse={() => setIsSidebarCollapsed(!isSidebarCollapsed)}
      />

      {/* Overlay for mobile sidebar */}
      {isSidebarOpen && (
        <div 
          className="fixed inset-0 bg-black/20 z-20 md:hidden"
          onClick={() => setIsSidebarOpen(false)}
        />
      )}

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden relative">
        {/* Header */}
        <header className="bg-white dark:bg-slate-900 border-b border-slate-200 dark:border-slate-800 h-20 px-6 flex items-center justify-between shrink-0 transition-colors duration-300 z-20">
          <div className="flex items-center gap-4">
            <button 
              onClick={() => setIsSidebarOpen(!isSidebarOpen)}
              className="md:hidden p-2 text-slate-500 hover:bg-slate-50 dark:text-slate-400 dark:hover:bg-slate-800 rounded-lg"
            >
              <Menu size={24} />
            </button>
            <h1 className="text-xl font-bold hidden md:block text-slate-800 dark:text-white">
              {activeTab === ActiveTab.DASHBOARD ? `${t('Welcome back')}, Dr. Robert! 👋` : t(activeTab)}
            </h1>
          </div>

          <div className="flex items-center gap-4">
            <div className="hidden md:flex items-center bg-slate-100 dark:bg-slate-800 rounded-xl px-4 py-2.5 w-64 border border-transparent focus-within:border-blue-400 focus-within:bg-white dark:focus-within:bg-slate-900 transition-all">
              <Search size={18} className="text-slate-400" />
              <input 
                type="text" 
                placeholder={t("Search...")}
                className="bg-transparent border-none outline-none text-sm ml-2 w-full placeholder:text-slate-400 text-slate-800 dark:text-slate-100"
              />
            </div>

            <button 
              onClick={toggleTheme}
              className="p-2.5 text-slate-500 hover:bg-slate-50 dark:text-slate-400 dark:hover:bg-slate-800 rounded-xl transition-colors"
              title={theme === 'light' ? "Switch to Dark Mode" : "Switch to Light Mode"}
            >
              {theme === 'light' ? <Moon size={20} /> : <Sun size={20} />}
            </button>
            
            {/* Notification Dropdown */}
            <div className="relative" ref={notificationRef}>
              <button 
                onClick={() => setIsNotificationsOpen(!isNotificationsOpen)}
                className={`relative p-2.5 rounded-xl transition-colors ${isNotificationsOpen ? 'bg-blue-50 text-blue-600 dark:bg-slate-800 dark:text-blue-400' : 'text-slate-500 hover:bg-slate-50 dark:text-slate-400 dark:hover:bg-slate-800'}`}
              >
                <Bell size={20} />
                {unreadCount > 0 && (
                  <span className="absolute top-2 right-2.5 w-2 h-2 bg-red-500 rounded-full ring-2 ring-white dark:ring-slate-900"></span>
                )}
              </button>

              {isNotificationsOpen && (
                <div className="absolute top-full right-0 mt-2 w-80 bg-white dark:bg-slate-900 rounded-2xl shadow-xl border border-slate-100 dark:border-slate-800 overflow-hidden z-50">
                   <div className="p-4 border-b border-slate-100 dark:border-slate-800 flex justify-between items-center">
                     <h3 className="font-bold text-slate-800 dark:text-white">Notifications</h3>
                     <div className="flex gap-2">
                       {unreadCount > 0 && (
                         <button onClick={markAllAsRead} className="text-xs font-medium text-blue-600 hover:text-blue-700 dark:text-blue-400">
                           Mark read
                         </button>
                       )}
                       {notifications.length > 0 && (
                         <button onClick={clearNotifications} className="text-xs font-medium text-slate-400 hover:text-slate-600 dark:hover:text-slate-200">
                           Clear
                         </button>
                       )}
                     </div>
                   </div>
                   <div className="max-h-[320px] overflow-y-auto">
                     {notifications.length === 0 ? (
                       <div className="p-8 text-center text-slate-500 dark:text-slate-400 text-sm">
                         No new notifications.
                       </div>
                     ) : (
                       notifications.map(n => (
                         <div key={n.id} className={`p-4 border-b border-slate-50 dark:border-slate-800/50 hover:bg-slate-50 dark:hover:bg-slate-800/50 transition-colors ${!n.read ? 'bg-blue-50/50 dark:bg-blue-900/10' : ''}`}>
                            <div className="flex gap-3">
                              <div className={`mt-0.5 p-1.5 rounded-full h-fit ${n.type === 'alert' ? 'bg-red-100 dark:bg-red-900/20' : n.type === 'success' ? 'bg-green-100 dark:bg-green-900/20' : 'bg-blue-100 dark:bg-blue-900/20'}`}>
                                {getNotificationIcon(n.type)}
                              </div>
                              <div className="flex-1">
                                <p className={`text-sm font-medium ${!n.read ? 'text-slate-900 dark:text-white' : 'text-slate-600 dark:text-slate-300'}`}>{n.title}</p>
                                <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5 leading-relaxed">{n.message}</p>
                                <p className="text-[10px] text-slate-400 mt-1.5">{n.time}</p>
                              </div>
                              {!n.read && <div className="w-2 h-2 rounded-full bg-blue-500 mt-2"></div>}
                            </div>
                         </div>
                       ))
                     )}
                   </div>
                   <button className="w-full p-3 text-sm font-medium text-slate-600 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors text-center border-t border-slate-100 dark:border-slate-800">
                     View All Notifications
                   </button>
                </div>
              )}
            </div>
            
            {/* Profile Dropdown */}
            <div className="relative pl-4 border-l border-slate-200 dark:border-slate-800" ref={profileRef}>
              <div 
                className="flex items-center gap-3 cursor-pointer group"
                onClick={() => setIsProfileOpen(!isProfileOpen)}
              >
                 <div className="text-right hidden sm:block">
                   <p className="text-sm font-bold text-slate-700 dark:text-slate-200 group-hover:text-blue-600 dark:group-hover:text-blue-400 transition-colors">Dr. Robert Fox</p>
                   <p className="text-xs text-slate-400">Chief Surgeon</p>
                 </div>
                 <img 
                   src="https://picsum.photos/40/40?random=10" 
                   alt="Profile" 
                   className={`w-10 h-10 rounded-full border-2 transition-all shadow-sm ${isProfileOpen ? 'border-blue-500 shadow-md ring-2 ring-blue-200 dark:ring-blue-900' : 'border-white dark:border-slate-700'}`}
                 />
              </div>

              {isProfileOpen && (
                <div className="absolute top-full right-0 mt-3 w-56 bg-white dark:bg-slate-900 rounded-2xl shadow-xl border border-slate-100 dark:border-slate-800 overflow-hidden z-50 animate-in fade-in zoom-in-95 duration-100">
                  <div className="p-4 border-b border-slate-100 dark:border-slate-800">
                    <p className="font-bold text-slate-800 dark:text-white">Dr. Robert Fox</p>
                    <p className="text-xs text-slate-500 dark:text-slate-400">robert.fox@merisewa.com</p>
                    <div className="mt-2 flex items-center gap-2">
                       <span className="w-2 h-2 rounded-full bg-green-500"></span>
                       <span className="text-xs text-slate-500 dark:text-slate-400">Online</span>
                    </div>
                  </div>
                  <div className="p-2">
                    <button 
                      onClick={() => { setActiveTab(ActiveTab.SETTINGS); setIsProfileOpen(false); }}
                      className="w-full flex items-center gap-3 px-3 py-2 text-sm text-slate-600 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800 rounded-xl transition-colors"
                    >
                      <User size={16} /> {t('My Profile')}
                    </button>
                    <button 
                      onClick={() => { setActiveTab(ActiveTab.SETTINGS); setIsProfileOpen(false); }}
                      className="w-full flex items-center gap-3 px-3 py-2 text-sm text-slate-600 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800 rounded-xl transition-colors"
                    >
                      <SettingsIcon size={16} /> {t('Settings')}
                    </button>
                    <button className="w-full flex items-center gap-3 px-3 py-2 text-sm text-slate-600 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800 rounded-xl transition-colors">
                      <HelpCircle size={16} /> {t('Help & Support')}
                    </button>
                  </div>
                  <div className="p-2 border-t border-slate-100 dark:border-slate-800">
                    <button 
                      onClick={handleLogout}
                      className="w-full flex items-center gap-3 px-3 py-2 text-sm text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-xl transition-colors font-medium"
                    >
                      <LogOut size={16} /> {t('Sign Out')}
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </header>

        {/* Dynamic Content */}
        <main className="flex-1 overflow-y-auto p-4 md:p-8 scroll-smooth">
          {activeTab === ActiveTab.PATIENTS ? (
            <Patients />
          ) : activeTab === ActiveTab.PRESCRIPTIONS ? (
            <Prescriptions />
          ) : activeTab === ActiveTab.APPOINTMENTS ? (
            <Appointments />
          ) : activeTab === ActiveTab.MESSAGES ? (
            <Messages />
          ) : activeTab === ActiveTab.DOCTORS ? (
            <Doctors />
          ) : activeTab === ActiveTab.PHARMACY ? (
            <Pharmacy />
          ) : activeTab === ActiveTab.SETTINGS ? (
            <Settings 
              currentSessionTimeout={sessionTimeout === -1 ? 'never' : (sessionTimeout / 60000).toString()} 
              onUpdateSessionTimeout={handleSessionTimeoutUpdate}
            />
          ) : (
            /* Standard Dashboard View */
            <div className="max-w-7xl mx-auto space-y-8">
              
              {/* Stats Row */}
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                {MOCK_STATS.map((stat, idx) => (
                  <StatCard key={idx} stat={stat} />
                ))}
              </div>

              {/* Charts Section */}
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                {/* Main Chart */}
                <div className="lg:col-span-2 bg-white dark:bg-slate-900 p-6 rounded-2xl border border-slate-100 dark:border-slate-800 shadow-sm transition-colors duration-300">
                  <div className="flex justify-between items-center mb-6">
                    <div>
                      <h3 className="text-lg font-bold text-slate-800 dark:text-white">{t('Patient Overview')}</h3>
                      <p className="text-sm text-slate-400">Admission statistics over time</p>
                    </div>
                    <div className="flex items-center gap-2">
                      <select 
                        value={timeRange}
                        onChange={(e) => setTimeRange(e.target.value)}
                        className="bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-700 dark:text-slate-200 text-xs rounded-lg px-3 py-2 outline-none cursor-pointer"
                      >
                        <option>Last 7 days</option>
                        <option>This Month</option>
                        <option>This Year</option>
                      </select>
                    </div>
                  </div>
                  <PatientOverviewChart data={chartData} range={timeRange} />
                </div>

                {/* Department Chart */}
                <div className="bg-white dark:bg-slate-900 p-6 rounded-2xl border border-slate-100 dark:border-slate-800 shadow-sm flex flex-col transition-colors duration-300">
                  <div className="flex justify-between items-center mb-4">
                    <h3 className="text-lg font-bold text-slate-800 dark:text-white">Departments</h3>
                    <button className="text-slate-400 hover:text-slate-600 dark:hover:text-slate-200"><MoreVertical size={20} /></button>
                  </div>
                  <DepartmentDonutChart data={DEPARTMENT_DATA} />
                  <div className="mt-4 space-y-3">
                    {DEPARTMENT_DATA.slice(0, 3).map((dept, i) => (
                      <div key={i} className="flex items-center justify-between text-sm">
                        <div className="flex items-center gap-2">
                          <div className="w-2 h-2 rounded-full" style={{ background: dept.color }} />
                          <span className="text-slate-600 dark:text-slate-300">{dept.name}</span>
                        </div>
                        <span className="font-semibold text-slate-800 dark:text-white">{dept.value}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              {/* Bottom Row: Patients & Doctors */}
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                
                {/* Recent Patients Table */}
                <div className="lg:col-span-2 bg-white dark:bg-slate-900 rounded-2xl border border-slate-100 dark:border-slate-800 shadow-sm overflow-hidden transition-colors duration-300">
                  <div className="p-6 border-b border-slate-100 dark:border-slate-800 flex justify-between items-center">
                    <h3 className="text-lg font-bold text-slate-800 dark:text-white">{t('Recent Admissions')}</h3>
                    <button className="text-sm font-medium text-blue-600 hover:text-blue-700 dark:text-blue-400 dark:hover:text-blue-300">View All</button>
                  </div>
                  <div className="overflow-x-auto">
                    <table className="w-full text-left text-sm">
                      <thead className="bg-slate-50 dark:bg-slate-800 text-slate-500 dark:text-slate-400">
                        <tr>
                          <th className="px-6 py-4 font-medium">Patient</th>
                          <th className="px-6 py-4 font-medium">Diagnosis</th>
                          <th className="px-6 py-4 font-medium">Status</th>
                          <th className="px-6 py-4 font-medium">Doctor</th>
                          <th className="px-6 py-4 font-medium">Action</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                        {RECENT_PATIENTS.map((patient) => (
                          <tr key={patient.id} className="hover:bg-slate-50/50 dark:hover:bg-slate-800/50 transition-colors">
                            <td className="px-6 py-4">
                              <div className="flex items-center gap-3">
                                <img src={patient.imgUrl} className="w-8 h-8 rounded-full" alt="" />
                                <span className="font-semibold text-slate-700 dark:text-slate-200">{patient.name}</span>
                              </div>
                            </td>
                            <td className="px-6 py-4 text-slate-600 dark:text-slate-400">{patient.diagnosis}</td>
                            <td className="px-6 py-4">
                              <span className={`
                                px-2.5 py-1 rounded-full text-xs font-bold
                                ${patient.status === 'Recovered' ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400' : ''}
                                ${patient.status === 'Admitted' ? 'bg-purple-100 text-purple-700 dark:bg-purple-900/30 dark:text-purple-400' : ''}
                                ${patient.status === 'On Treatment' ? 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400' : ''}
                              `}>
                                {patient.status}
                              </span>
                            </td>
                            <td className="px-6 py-4 text-slate-600 dark:text-slate-400">{patient.doctor}</td>
                            <td className="px-6 py-4">
                              <button className="text-slate-400 hover:text-blue-600 dark:hover:text-blue-400"><MoreVertical size={16} /></button>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>

                {/* Doctors List */}
                <div className="bg-white dark:bg-slate-900 rounded-2xl border border-slate-100 dark:border-slate-800 shadow-sm p-6 transition-colors duration-300">
                  <div className="flex justify-between items-center mb-6">
                    <h3 className="text-lg font-bold text-slate-800 dark:text-white">{t('Available Doctors')}</h3>
                    <button className="p-1.5 hover:bg-slate-50 dark:hover:bg-slate-800 rounded-lg text-slate-400"><Filter size={18} /></button>
                  </div>
                  <div className="space-y-4">
                    {AVAILABLE_DOCTORS.map((doctor) => (
                      <div key={doctor.id} className="flex items-center justify-between p-3 rounded-xl border border-slate-50 dark:border-slate-800 hover:border-blue-100 dark:hover:border-blue-900 hover:bg-blue-50/30 dark:hover:bg-blue-900/10 transition-all cursor-pointer group">
                        <div className="flex items-center gap-3">
                          <div className="relative">
                            <img src={doctor.imgUrl} className="w-10 h-10 rounded-full" alt="" />
                            <div className={`absolute bottom-0 right-0 w-2.5 h-2.5 rounded-full border-2 border-white dark:border-slate-900
                              ${doctor.status === 'Available' ? 'bg-green-500' : 
                                doctor.status === 'In Surgery' ? 'bg-red-500' : 'bg-slate-400'}
                            `}></div>
                          </div>
                          <div>
                            <p className="font-semibold text-slate-800 dark:text-slate-200 text-sm group-hover:text-blue-700 dark:group-hover:text-blue-400">{doctor.name}</p>
                            <p className="text-xs text-slate-400">{doctor.specialty}</p>
                          </div>
                        </div>
                        <span className={`text-xs font-medium px-2 py-1 rounded-lg
                          ${doctor.status === 'Available' ? 'bg-green-50 text-green-600 dark:bg-green-900/20 dark:text-green-400' : 'bg-slate-100 text-slate-500 dark:bg-slate-800 dark:text-slate-400'}
                        `}>
                          {doctor.status === 'Available' ? 'Book' : 'Busy'}
                        </span>
                      </div>
                    ))}
                  </div>
                  <button className="w-full mt-6 py-3 border border-dashed border-slate-300 dark:border-slate-700 rounded-xl text-sm font-medium text-slate-500 hover:text-blue-600 hover:border-blue-300 hover:bg-blue-50 dark:hover:bg-slate-800 transition-all flex items-center justify-center gap-2">
                    <Plus size={16} /> Add New Doctor
                  </button>
                </div>

              </div>
            </div>
          )}
        </main>
      </div>

      {/* Floating AI Button - Only visible when NOT in Messages tab to avoid overlap */}
      {activeTab !== ActiveTab.MESSAGES && (
        <button 
          onClick={() => setIsAIModalOpen(true)}
          className="fixed bottom-8 right-8 z-40 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white p-4 rounded-full shadow-xl shadow-blue-300 dark:shadow-none transition-transform hover:scale-105 group"
        >
          <Sparkles size={24} className="group-hover:animate-pulse" />
          <span className="absolute right-full mr-3 top-1/2 -translate-y-1/2 bg-slate-800 text-white text-xs px-2 py-1 rounded opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap">
            Ask AI Assistant
          </span>
        </button>
      )}

      {/* AI Modal */}
      <AIAssistantModal 
        isOpen={isAIModalOpen} 
        onClose={() => setIsAIModalOpen(false)} 
        dashboardData={{ stats: MOCK_STATS, patients: RECENT_PATIENTS }}
      />
    </div>
  );
};

export default App;
