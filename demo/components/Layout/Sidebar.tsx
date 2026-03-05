
import React from 'react';
import { 
  LayoutDashboard, 
  Users, 
  CalendarDays, 
  Stethoscope, 
  MessageSquare, 
  Settings, 
  LogOut,
  Activity,
  Pill,
  ClipboardPlus,
  Timer,
  ChevronLeft,
  ChevronRight
} from 'lucide-react';
import { ActiveTab } from '../../types';
import { useLanguage } from '../../context/LanguageContext';

interface SidebarProps {
  activeTab: ActiveTab;
  setActiveTab: (tab: ActiveTab) => void;
  isOpen: boolean;
  onLogout: () => void;
  timeLeft: number;
  isCollapsed: boolean;
  toggleCollapse: () => void;
}

const Sidebar: React.FC<SidebarProps> = ({ 
  activeTab, 
  setActiveTab, 
  isOpen, 
  onLogout, 
  timeLeft,
  isCollapsed,
  toggleCollapse
}) => {
  const { t } = useLanguage();

  const menuItems = [
    { id: ActiveTab.DASHBOARD, label: t('Dashboard'), icon: <LayoutDashboard size={20} /> },
    { id: ActiveTab.PATIENTS, label: t('Patients'), icon: <Users size={20} /> },
    { id: ActiveTab.APPOINTMENTS, label: t('Appointments'), icon: <CalendarDays size={20} /> },
    { id: ActiveTab.DOCTORS, label: t('Doctors'), icon: <Stethoscope size={20} /> },
    { id: ActiveTab.PRESCRIPTIONS, label: t('Prescriptions'), icon: <ClipboardPlus size={20} /> },
    { id: ActiveTab.MESSAGES, label: t('Messages'), icon: <MessageSquare size={20} />, badge: 3 },
  ];

  const secondaryItems = [
    { id: ActiveTab.SETTINGS, label: t('Settings'), icon: <Settings size={20} /> },
  ];

  const formatTime = (ms: number) => {
    if (ms === Infinity) return "∞";
    const totalSeconds = Math.max(0, Math.floor(ms / 1000));
    const minutes = Math.floor(totalSeconds / 60);
    const seconds = totalSeconds % 60;
    return `${minutes}:${seconds.toString().padStart(2, '0')}`;
  };

  const getTimerColorClass = (ms: number) => {
    if (ms === Infinity) return 'text-emerald-600 bg-emerald-50 border-emerald-200 dark:text-emerald-400 dark:bg-emerald-900/20 dark:border-emerald-800';
    
    const minutes = ms / 60000;
    if (minutes <= 3) return 'text-red-600 bg-red-50 border-red-200 dark:text-red-400 dark:bg-red-900/20 dark:border-red-800';
    if (minutes <= 8) return 'text-orange-600 bg-orange-50 border-orange-200 dark:text-orange-400 dark:bg-orange-900/20 dark:border-orange-800';
    return 'text-emerald-600 bg-emerald-50 border-emerald-200 dark:text-emerald-400 dark:bg-emerald-900/20 dark:border-emerald-800';
  };

  return (
    <div className={`
      fixed inset-y-0 left-0 z-30 bg-white dark:bg-slate-900 border-r border-slate-200 dark:border-slate-800 transform transition-all duration-300 ease-in-out
      ${isOpen ? 'translate-x-0' : '-translate-x-full'} 
      md:translate-x-0 md:static md:inset-auto md:flex md:flex-col
      ${isCollapsed ? 'w-20' : 'w-64'}
    `}>
      {/* Desktop Collapse Toggle Button */}
      <button
        onClick={toggleCollapse}
        className="hidden md:flex absolute -right-3 top-9 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 p-1 rounded-full text-slate-500 hover:text-blue-600 shadow-sm z-50 items-center justify-center transition-colors"
        title={isCollapsed ? "Expand Sidebar" : "Collapse Sidebar"}
      >
        {isCollapsed ? <ChevronRight size={14} /> : <ChevronLeft size={14} />}
      </button>

      {/* Logo */}
      <div className={`flex items-center ${isCollapsed ? 'justify-center' : 'justify-center'} h-20 border-b border-slate-100 dark:border-slate-800 transition-all duration-300`}>
        <div className="flex items-center gap-2 overflow-hidden whitespace-nowrap">
          <div className="bg-blue-600 p-1.5 rounded-lg shrink-0">
            <Activity className="text-white" size={24} />
          </div>
          <span className={`text-xl font-bold text-slate-800 dark:text-white tracking-tight transition-opacity duration-200 ${isCollapsed ? 'opacity-0 w-0 hidden' : 'opacity-100'}`}>
            Meri Sewa
          </span>
        </div>
      </div>

      {/* Main Menu */}
      <div className="flex-1 overflow-y-auto py-6 px-3 space-y-1">
        {!isCollapsed && (
          <p className="px-4 text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2 animate-fadeIn">{t('Main Menu')}</p>
        )}
        
        {menuItems.map((item) => (
          <button
            key={item.id}
            onClick={() => setActiveTab(item.id)}
            title={isCollapsed ? item.label : ''}
            className={`
              w-full flex items-center ${isCollapsed ? 'justify-center px-0' : 'justify-between px-4'} py-3 rounded-xl transition-all duration-200 group relative
              ${activeTab === item.id 
                ? 'bg-blue-600 text-white shadow-lg shadow-blue-200 dark:shadow-none' 
                : 'text-slate-500 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-800 hover:text-blue-600 dark:hover:text-blue-400'}
            `}
          >
            <div className="flex items-center gap-3">
              {item.icon}
              <span className={`font-medium text-sm transition-all duration-200 ${isCollapsed ? 'hidden w-0 opacity-0' : 'block opacity-100'}`}>
                {item.label}
              </span>
            </div>
            {!isCollapsed && item.badge && (
              <span className={`
                text-xs font-bold px-2 py-0.5 rounded-full
                ${activeTab === item.id ? 'bg-white/20 text-white' : 'bg-blue-100 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400'}
              `}>
                {item.badge}
              </span>
            )}
            {isCollapsed && item.badge && (
              <span className="absolute top-2 right-2 w-2 h-2 bg-blue-600 rounded-full border-2 border-white dark:border-slate-900"></span>
            )}
          </button>
        ))}

        {!isCollapsed && (
          <p className="px-4 text-xs font-semibold text-slate-400 uppercase tracking-wider mt-8 mb-2 animate-fadeIn">{t('Management')}</p>
        )}
        {isCollapsed && <div className="h-4"></div>}

        <button 
          onClick={() => setActiveTab(ActiveTab.PHARMACY)}
          title={isCollapsed ? t("Pharmacy") : ""}
          className={`
            w-full flex items-center ${isCollapsed ? 'justify-center' : 'gap-3 px-4'} py-3 rounded-xl transition-all duration-200
            ${activeTab === ActiveTab.PHARMACY 
              ? 'bg-blue-600 text-white shadow-lg shadow-blue-200 dark:shadow-none' 
              : 'text-slate-500 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-800 hover:text-blue-600 dark:hover:text-blue-400'}
          `}
        >
           <Pill size={20} />
           <span className={`font-medium text-sm transition-all duration-200 ${isCollapsed ? 'hidden w-0 opacity-0' : 'block opacity-100'}`}>{t('Pharmacy')}</span>
        </button>
        
        {secondaryItems.map((item) => (
          <button
            key={item.id}
            onClick={() => setActiveTab(item.id)}
            title={isCollapsed ? item.label : ""}
            className={`
              w-full flex items-center ${isCollapsed ? 'justify-center' : 'gap-3 px-4'} py-3 rounded-xl transition-all duration-200
              ${activeTab === item.id 
                ? 'bg-blue-600 text-white shadow-lg shadow-blue-200 dark:shadow-none' 
                : 'text-slate-500 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-800 hover:text-blue-600 dark:hover:text-blue-400'}
            `}
          >
            {item.icon}
            <span className={`font-medium text-sm transition-all duration-200 ${isCollapsed ? 'hidden w-0 opacity-0' : 'block opacity-100'}`}>
              {item.label}
            </span>
          </button>
        ))}
      </div>

      {/* Profile/Logout & Timer */}
      <div className="p-4 border-t border-slate-100 dark:border-slate-800 space-y-3">
        {/* Session Timer Widget */}
        <div 
          className={`flex items-center ${isCollapsed ? 'justify-center px-0' : 'justify-between px-4'} py-2.5 rounded-xl border transition-all ${getTimerColorClass(timeLeft)}`}
          title={isCollapsed ? `${t('Session')}: ${formatTime(timeLeft)}` : ''}
        >
           <div className="flex items-center gap-2">
             <Timer size={16} />
             <span className={`text-xs font-semibold ${isCollapsed ? 'hidden' : 'block'}`}>{t('Session')}</span>
           </div>
           <span className={`font-mono font-bold text-sm ${isCollapsed ? 'hidden' : 'block'}`}>{formatTime(timeLeft)}</span>
        </div>

        <button 
          onClick={onLogout}
          title={isCollapsed ? t("Sign Out") : ""}
          className={`flex items-center ${isCollapsed ? 'justify-center' : 'gap-3 px-4'} w-full py-3 text-slate-500 hover:text-red-500 dark:text-slate-400 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-xl transition-colors`}
        >
          <LogOut size={20} />
          <span className={`font-medium text-sm transition-all duration-200 ${isCollapsed ? 'hidden w-0 opacity-0' : 'block opacity-100'}`}>{t('Sign Out')}</span>
        </button>
      </div>
    </div>
  );
};

export default Sidebar;
