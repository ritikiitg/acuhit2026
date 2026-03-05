
import React from 'react';
import { StatMetric } from '../../types';
import { Users, Calendar, Activity, Bed, ArrowUp, ArrowDown } from 'lucide-react';

interface StatCardProps {
  stat: StatMetric;
}

const StatCard: React.FC<StatCardProps> = ({ stat }) => {
  const getIcon = () => {
    switch (stat.iconName) {
      case 'users': return <Users size={24} className="text-white" />;
      case 'calendar': return <Calendar size={24} className="text-white" />;
      case 'activity': return <Activity size={24} className="text-white" />;
      case 'bed': return <Bed size={24} className="text-white" />;
      default: return <Activity size={24} className="text-white" />;
    }
  };

  const getColorClass = () => {
    switch (stat.color) {
      case 'blue': return 'bg-blue-500 shadow-blue-200 dark:shadow-none';
      case 'green': return 'bg-emerald-500 shadow-emerald-200 dark:shadow-none';
      case 'purple': return 'bg-purple-500 shadow-purple-200 dark:shadow-none';
      case 'orange': return 'bg-orange-500 shadow-orange-200 dark:shadow-none';
      default: return 'bg-blue-500 shadow-blue-200 dark:shadow-none';
    }
  };

  return (
    <div className="bg-white dark:bg-slate-900 p-6 rounded-2xl border border-slate-100 dark:border-slate-800 shadow-sm hover:shadow-md transition-all duration-200">
      <div className="flex justify-between items-start">
        <div>
          <p className="text-sm font-medium text-slate-500 dark:text-slate-400 mb-1">{stat.title}</p>
          <h3 className="text-2xl font-bold text-slate-800 dark:text-white">{stat.value}</h3>
        </div>
        <div className={`${getColorClass()} p-3 rounded-xl shadow-lg`}>
          {getIcon()}
        </div>
      </div>
      <div className="mt-4 flex items-center gap-2">
        <span className={`
          flex items-center gap-1 text-xs font-bold px-2 py-1 rounded-full
          ${stat.trend >= 0 ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400' : 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400'}
        `}>
          {stat.trend >= 0 ? <ArrowUp size={12} /> : <ArrowDown size={12} />}
          {Math.abs(stat.trend)}%
        </span>
        <span className="text-xs text-slate-400">{stat.trendLabel}</span>
      </div>
    </div>
  );
};

export default StatCard;
