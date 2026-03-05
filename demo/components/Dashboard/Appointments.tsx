
import React, { useState } from 'react';
import { 
  Plus, 
  Search, 
  Calendar, 
  Clock, 
  User, 
  MoreVertical, 
  MapPin, 
  CheckCircle, 
  XCircle, 
  AlertCircle,
  X,
  Filter,
  ChevronDown,
  Stethoscope
} from 'lucide-react';
import { Appointment } from '../../types';

const MOCK_APPOINTMENTS: Appointment[] = [
  {
    id: 'APT-001',
    patientName: 'Jane Cooper',
    doctorName: 'Dr. Esther Howard',
    specialty: 'Orthopedic',
    date: '2025-03-24',
    time: '09:00 AM',
    type: 'Check-up',
    status: 'Confirmed',
    notes: 'Follow up on fracture recovery.',
    avatarUrl: 'https://picsum.photos/40/40?random=1'
  },
  {
    id: 'APT-002',
    patientName: 'Guy Hawkins',
    doctorName: 'Dr. Albert Flores',
    specialty: 'Cardiologist',
    date: '2025-03-24',
    time: '10:30 AM',
    type: 'Consultation',
    status: 'Scheduled',
    notes: 'Complaint of chest pain.',
    avatarUrl: 'https://picsum.photos/40/40?random=2'
  },
  {
    id: 'APT-003',
    patientName: 'Robert Fox',
    doctorName: 'Dr. Cameron Will',
    specialty: 'Neurologist',
    date: '2025-03-24',
    time: '02:00 PM',
    type: 'Follow-up',
    status: 'Completed',
    avatarUrl: 'https://picsum.photos/40/40?random=3'
  },
  {
    id: 'APT-004',
    patientName: 'Kristin Watson',
    doctorName: 'Dr. Esther Howard',
    specialty: 'Orthopedic',
    date: '2025-03-25',
    time: '11:00 AM',
    type: 'Surgery',
    status: 'Scheduled',
    notes: 'Minor arthroscopic surgery.',
    avatarUrl: 'https://picsum.photos/40/40?random=12'
  }
];

const Appointments: React.FC = () => {
  const [appointments, setAppointments] = useState<Appointment[]>(MOCK_APPOINTMENTS);
  const [activeTab, setActiveTab] = useState<'Upcoming' | 'Completed' | 'Cancelled'>('Upcoming');
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');

  const initialFormState: Appointment = {
    id: '',
    patientName: '',
    doctorName: '',
    specialty: 'General',
    date: new Date().toISOString().split('T')[0],
    time: '09:00',
    type: 'Consultation',
    status: 'Scheduled',
    notes: ''
  };

  const [formData, setFormData] = useState<Appointment>(initialFormState);

  const handleOpenModal = (appointment?: Appointment) => {
    if (appointment) {
      setEditingId(appointment.id);
      setFormData({ ...appointment });
    } else {
      setEditingId(null);
      setFormData({
        ...initialFormState,
        id: `APT-${Math.floor(Math.random() * 10000)}`,
        avatarUrl: `https://picsum.photos/40/40?random=${Math.floor(Math.random() * 100)}`
      });
    }
    setIsModalOpen(true);
  };

  const handleSave = () => {
    // Simple validation
    if (!formData.patientName || !formData.doctorName || !formData.date) return;

    // Convert 24h time input to AM/PM for display if needed, but keeping simple for now
    let displayTime = formData.time;
    try {
        const [hours, minutes] = formData.time.split(':');
        const h = parseInt(hours);
        const ampm = h >= 12 ? 'PM' : 'AM';
        const h12 = h % 12 || 12;
        displayTime = `${h12}:${minutes} ${ampm}`;
    } catch (e) {
        // fallback
    }

    const appointmentToSave = { ...formData, time: displayTime.includes('M') ? formData.time : displayTime };

    if (editingId) {
      setAppointments(appointments.map(a => a.id === editingId ? appointmentToSave : a));
    } else {
      setAppointments([...appointments, appointmentToSave]);
    }
    setIsModalOpen(false);
  };

  const handleDelete = (id: string) => {
    if (confirm('Cancel this appointment?')) {
      setAppointments(appointments.map(a => a.id === id ? { ...a, status: 'Cancelled' } : a));
    }
  };

  const filteredAppointments = appointments.filter(a => {
    const matchesSearch = a.patientName.toLowerCase().includes(searchTerm.toLowerCase()) || 
                          a.doctorName.toLowerCase().includes(searchTerm.toLowerCase());
    
    let matchesTab = true;
    if (activeTab === 'Upcoming') {
      matchesTab = ['Scheduled', 'Confirmed'].includes(a.status);
    } else if (activeTab === 'Completed') {
      matchesTab = a.status === 'Completed';
    } else if (activeTab === 'Cancelled') {
      matchesTab = a.status === 'Cancelled';
    }

    return matchesSearch && matchesTab;
  });

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'Confirmed': return 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400';
      case 'Scheduled': return 'bg-purple-100 text-purple-700 dark:bg-purple-900/30 dark:text-purple-400';
      case 'Completed': return 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400';
      case 'Cancelled': return 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400';
      default: return 'bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-400';
    }
  };

  return (
    <div className="max-w-7xl mx-auto space-y-8 p-2">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
           <h2 className="text-2xl font-bold text-slate-800 dark:text-white">Appointments</h2>
           <p className="text-slate-500 dark:text-slate-400">Schedule and manage patient visits</p>
        </div>
        <button 
          onClick={() => handleOpenModal()}
          className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2.5 rounded-xl font-medium shadow-lg shadow-blue-200 dark:shadow-none transition-all flex items-center gap-2"
        >
          <Plus size={20} />
          New Appointment
        </button>
      </div>

      {/* Tabs & Search */}
      <div className="flex flex-col lg:flex-row justify-between items-center gap-4 bg-white dark:bg-slate-900 p-2 rounded-2xl border border-slate-100 dark:border-slate-800 shadow-sm transition-colors">
        <div className="flex p-1 bg-slate-100 dark:bg-slate-800 rounded-xl w-full lg:w-auto">
          {(['Upcoming', 'Completed', 'Cancelled'] as const).map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`
                flex-1 px-6 py-2 rounded-lg text-sm font-medium transition-all
                ${activeTab === tab ? 'bg-white dark:bg-slate-700 text-blue-600 dark:text-blue-400 shadow-sm' : 'text-slate-500 dark:text-slate-400 hover:text-slate-700 dark:hover:text-slate-300'}
              `}
            >
              {tab}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-3 w-full lg:w-auto px-2">
          <div className="relative flex-1 lg:w-64">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
            <input 
              type="text" 
              placeholder="Search appointments..." 
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full pl-9 pr-4 py-2 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-400 focus:bg-white dark:focus:bg-slate-900 transition-all text-sm text-slate-800 dark:text-white"
            />
          </div>
          <button className="p-2 text-slate-500 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-800 rounded-lg border border-transparent hover:border-slate-200 dark:hover:border-slate-700 transition-all">
            <Filter size={18} />
          </button>
        </div>
      </div>

      {/* Appointment List */}
      <div className="grid gap-4">
        {filteredAppointments.length === 0 ? (
          <div className="text-center py-16 bg-white dark:bg-slate-900 rounded-2xl border border-slate-100 dark:border-slate-800 border-dashed">
            <div className="bg-slate-50 dark:bg-slate-800 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
              <Calendar className="text-slate-400" size={32} />
            </div>
            <h3 className="text-lg font-medium text-slate-900 dark:text-white">No appointments found</h3>
            <p className="text-slate-500 dark:text-slate-400">There are no {activeTab.toLowerCase()} appointments.</p>
          </div>
        ) : (
          filteredAppointments.map((apt) => (
            <div key={apt.id} className="bg-white dark:bg-slate-900 p-5 rounded-2xl border border-slate-100 dark:border-slate-800 shadow-sm hover:shadow-md transition-all group relative overflow-hidden">
               {/* Left accent border based on type */}
               <div className={`absolute left-0 top-0 bottom-0 w-1 
                 ${apt.type === 'Emergency' ? 'bg-red-500' : 
                   apt.type === 'Surgery' ? 'bg-purple-500' : 'bg-blue-500'}
               `} />

               <div className="flex flex-col lg:flex-row lg:items-center gap-6 pl-2">
                  {/* Time & Date */}
                  <div className="flex lg:flex-col items-center gap-2 lg:gap-0 min-w-[100px] border-b lg:border-b-0 lg:border-r border-slate-100 dark:border-slate-800 pb-3 lg:pb-0 lg:pr-6">
                    <div className="text-2xl font-bold text-slate-800 dark:text-white">{apt.time}</div>
                    <div className="text-sm font-medium text-slate-500 dark:text-slate-400 flex items-center gap-1">
                      <Calendar size={12} /> {new Date(apt.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
                    </div>
                  </div>

                  {/* Patient & Doctor Info */}
                  <div className="flex-1 grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div className="flex items-center gap-4">
                      <img src={apt.avatarUrl} alt="" className="w-12 h-12 rounded-full object-cover border-2 border-white dark:border-slate-700 shadow-sm" />
                      <div>
                        <h4 className="font-bold text-slate-800 dark:text-white text-lg">{apt.patientName}</h4>
                        <div className="flex items-center gap-2 text-sm text-slate-500 dark:text-slate-400">
                           <span className={`px-2 py-0.5 rounded text-xs font-medium bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700`}>
                             {apt.type}
                           </span>
                           {apt.notes && (
                             <span className="truncate max-w-[150px]" title={apt.notes}>• {apt.notes}</span>
                           )}
                        </div>
                      </div>
                    </div>

                    <div className="flex items-center gap-3">
                      <div className="bg-blue-50 dark:bg-blue-900/20 p-2.5 rounded-lg text-blue-600 dark:text-blue-400">
                        <Stethoscope size={20} />
                      </div>
                      <div>
                        <p className="font-medium text-slate-800 dark:text-white">{apt.doctorName}</p>
                        <p className="text-xs text-slate-500 dark:text-slate-400">{apt.specialty}</p>
                      </div>
                    </div>
                  </div>

                  {/* Status & Actions */}
                  <div className="flex items-center justify-between lg:justify-end gap-4 mt-4 lg:mt-0 pt-4 lg:pt-0 border-t lg:border-t-0 border-slate-100 dark:border-slate-800">
                    <span className={`px-3 py-1 rounded-full text-xs font-bold ${getStatusColor(apt.status)}`}>
                      {apt.status}
                    </span>
                    
                    <div className="flex items-center gap-2">
                      {activeTab === 'Upcoming' && (
                        <>
                          <button 
                            onClick={() => handleOpenModal(apt)}
                            className="p-2 text-slate-400 hover:text-blue-600 dark:hover:text-blue-400 hover:bg-blue-50 dark:hover:bg-slate-800 rounded-lg transition-colors"
                            title="Reschedule / Edit"
                          >
                            <MoreVertical size={18} />
                          </button>
                          <button 
                             onClick={() => handleDelete(apt.id)}
                             className="p-2 text-slate-400 hover:text-red-600 dark:hover:text-red-400 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-lg transition-colors"
                             title="Cancel Appointment"
                          >
                            <XCircle size={18} />
                          </button>
                        </>
                      )}
                      {activeTab !== 'Upcoming' && (
                         <button 
                            className="text-sm text-slate-400 hover:text-blue-600 dark:hover:text-blue-400 font-medium px-3 py-1 hover:bg-slate-50 dark:hover:bg-slate-800 rounded-lg"
                         >
                            View Details
                         </button>
                      )}
                    </div>
                  </div>
               </div>
            </div>
          ))
        )}
      </div>

      {/* Schedule Modal */}
      {isModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
          <div className="bg-white dark:bg-slate-900 rounded-2xl shadow-2xl w-full max-w-lg overflow-hidden flex flex-col max-h-[90vh] transition-colors">
            <div className="bg-slate-50 dark:bg-slate-950 border-b border-slate-100 dark:border-slate-800 p-6 flex justify-between items-center">
               <h3 className="text-xl font-bold text-slate-800 dark:text-white">
                 {editingId ? 'Edit Appointment' : 'Schedule Appointment'}
               </h3>
               <button 
                 onClick={() => setIsModalOpen(false)}
                 className="text-slate-400 hover:bg-slate-200 dark:hover:bg-slate-800 p-2 rounded-full transition-colors"
               >
                 <X size={20} />
               </button>
            </div>
            
            <div className="p-6 space-y-4 overflow-y-auto">
              <div>
                <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Patient Name</label>
                <div className="relative">
                  <User className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" size={16} />
                  <input 
                    type="text" 
                    value={formData.patientName}
                    onChange={(e) => setFormData({...formData, patientName: e.target.value})}
                    className="w-full pl-10 pr-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white"
                    placeholder="Search or enter name"
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Doctor</label>
                <div className="relative">
                  <Stethoscope className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" size={16} />
                  <select 
                    value={formData.doctorName}
                    onChange={(e) => setFormData({...formData, doctorName: e.target.value})}
                    className="w-full pl-10 pr-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-500 appearance-none text-slate-800 dark:text-white"
                  >
                    <option value="">Select Doctor</option>
                    <option value="Dr. Esther Howard">Dr. Esther Howard (Orthopedic)</option>
                    <option value="Dr. Albert Flores">Dr. Albert Flores (Cardiologist)</option>
                    <option value="Dr. Cameron Will">Dr. Cameron Will (Neurologist)</option>
                  </select>
                  <ChevronDown className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 pointer-events-none" size={16} />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Date</label>
                  <div className="relative">
                     <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" size={16} />
                     <input 
                       type="date"
                       value={formData.date}
                       onChange={(e) => setFormData({...formData, date: e.target.value})}
                       className="w-full pl-10 pr-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white"
                     />
                  </div>
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Time</label>
                  <div className="relative">
                     <Clock className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" size={16} />
                     <input 
                       type="time"
                       value={formData.time.replace(' AM', '').replace(' PM', '')}
                       onChange={(e) => setFormData({...formData, time: e.target.value})}
                       className="w-full pl-10 pr-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white"
                     />
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                   <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Type</label>
                   <select 
                     value={formData.type}
                     onChange={(e) => setFormData({...formData, type: e.target.value as any})}
                     className="w-full px-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white"
                   >
                     <option value="Check-up">Check-up</option>
                     <option value="Consultation">Consultation</option>
                     <option value="Surgery">Surgery</option>
                     <option value="Emergency">Emergency</option>
                     <option value="Follow-up">Follow-up</option>
                   </select>
                </div>
                <div>
                   <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Status</label>
                   <select 
                     value={formData.status}
                     onChange={(e) => setFormData({...formData, status: e.target.value as any})}
                     className="w-full px-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white"
                   >
                     <option value="Scheduled">Scheduled</option>
                     <option value="Confirmed">Confirmed</option>
                     <option value="Completed">Completed</option>
                     <option value="Cancelled">Cancelled</option>
                   </select>
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Notes</label>
                <textarea 
                  value={formData.notes}
                  onChange={(e) => setFormData({...formData, notes: e.target.value})}
                  className="w-full px-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-500 h-24 resize-none text-slate-800 dark:text-white"
                  placeholder="Additional instructions or symptoms..."
                ></textarea>
              </div>

            </div>

            <div className="p-6 border-t border-slate-100 dark:border-slate-800 flex justify-end gap-3 bg-slate-50 dark:bg-slate-950">
              <button 
                onClick={() => setIsModalOpen(false)}
                className="px-5 py-2.5 text-slate-600 dark:text-slate-300 font-medium hover:bg-slate-200 dark:hover:bg-slate-800 rounded-xl transition-colors"
              >
                Cancel
              </button>
              <button 
                onClick={handleSave}
                className="px-5 py-2.5 bg-blue-600 text-white font-medium hover:bg-blue-700 rounded-xl shadow-lg shadow-blue-200 dark:shadow-none transition-colors"
              >
                {editingId ? 'Save Changes' : 'Schedule'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Appointments;
