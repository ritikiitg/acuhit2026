
import React from 'react';
import { 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Legend
} from 'recharts';
import { ChartDataPoint, DepartmentData } from '../../types';
import { useTheme } from '../../context/ThemeContext';

interface PatientOverviewProps {
  data: ChartDataPoint[];
  range: string;
}

export const PatientOverviewChart: React.FC<PatientOverviewProps> = ({ data, range }) => {
  const { theme } = useTheme();
  const isDark = theme === 'dark';

  // Dynamic bar size based on range density
  const getBarSize = () => {
    if (range === 'This Month') return 8; // Thinner for 30+ data points
    return 32; // Thicker for 7 or 12 data points
  };

  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart
          data={data}
          margin={{ top: 10, right: 10, left: -20, bottom: 0 }}
          barSize={getBarSize()}
        >
          <CartesianGrid strokeDasharray="3 3" vertical={false} stroke={isDark ? '#334155' : '#e2e8f0'} />
          <XAxis 
            dataKey="name" 
            axisLine={false} 
            tickLine={false} 
            tick={{ fill: isDark ? '#94a3b8' : '#64748b', fontSize: 12 }} 
            dy={10}
            interval={range === 'This Month' ? 2 : 0} // Skip labels on dense views if needed
          />
          <YAxis 
            axisLine={false} 
            tickLine={false} 
            tick={{ fill: isDark ? '#94a3b8' : '#64748b', fontSize: 12 }} 
          />
          <Tooltip 
            cursor={{ fill: isDark ? '#1e293b' : '#f1f5f9' }}
            contentStyle={{ 
              borderRadius: '12px', 
              border: 'none', 
              boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)',
              backgroundColor: isDark ? '#1e293b' : '#fff',
              color: isDark ? '#fff' : '#000'
            }}
          />
          <Bar dataKey="inpatient" name="Inpatient" stackId="a" fill="#3b82f6" radius={[0, 0, 4, 4]} />
          <Bar dataKey="outpatient" name="Outpatient" stackId="a" fill="#60a5fa" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};

interface DepartmentDonutProps {
  data: DepartmentData[];
}

export const DepartmentDonutChart: React.FC<DepartmentDonutProps> = ({ data }) => {
  const { theme } = useTheme();
  const isDark = theme === 'dark';

  return (
    <div className="h-64 w-full relative">
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie
            data={data}
            cx="50%"
            cy="50%"
            innerRadius={60}
            outerRadius={80}
            paddingAngle={5}
            dataKey="value"
            stroke={isDark ? '#0f172a' : '#fff'}
          >
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={entry.color} strokeWidth={2} />
            ))}
          </Pie>
          <Tooltip 
            contentStyle={{ 
              borderRadius: '8px', 
              border: 'none',
              backgroundColor: isDark ? '#1e293b' : '#fff',
              color: isDark ? '#fff' : '#000'
            }} 
          />
          <Legend 
             verticalAlign="bottom" 
             height={36} 
             iconType="circle"
             wrapperStyle={{ fontSize: '12px', paddingTop: '20px', color: isDark ? '#94a3b8' : '#64748b' }}
          />
        </PieChart>
      </ResponsiveContainer>
      {/* Center Text */}
      <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-[60%] text-center">
        <p className="text-2xl font-bold text-slate-800 dark:text-white">12k</p>
        <p className="text-xs text-slate-400">Total Patients</p>
      </div>
    </div>
  );
};
