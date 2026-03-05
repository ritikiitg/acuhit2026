
import React, { useState, useRef } from 'react';
import { 
  Plus, 
  Search, 
  Filter, 
  MoreVertical, 
  Mail, 
  Phone, 
  MapPin, 
  Stethoscope, 
  Clock, 
  Edit2, 
  Trash2, 
  X, 
  Camera,
  CheckCircle,
  XCircle,
  Briefcase
} from 'lucide-react';
import { Doctor } from '../../types';

const MOCK_DOCTORS: Doctor[] = [
  { 
    id: 'DR-001', 
    name: 'Dr. Esther Howard', 
    specialty: 'Orthopedic', 
    status: 'Available', 
    email: 'esther.h@merisewa.com',
    phone: '(225) 555-0118',
    experience: '8 Years',
    patients: 1240,
    imgUrl: 'https://picsum.photos/200/200?random=4' 
  },
  { 
    id: 'DR-002', 
    name: 'Dr. Albert Flores', 
    specialty: 'Cardiologist', 
    status: 'In Surgery', 
    email: 'albert.f@merisewa.com',
    phone: '(205) 555-0100',
    experience: '12 Years',
    patients: 850,
    imgUrl: 'https://picsum.photos/200/200?random=5' 
  },
  { 
    id: 'DR-003', 
    name: 'Dr. Cameron Will', 
    specialty: 'Neurologist', 
    status: 'On Leave', 
    email: 'cameron.w@merisewa.com',
    phone: '(302) 555-0107',
    experience: '5 Years',
    patients: 420,
    imgUrl: 'https://picsum.photos/200/200?random=6' 
  },
  { 
    id: 'DR-004', 
    name: 'Dr. Jenny Wilson', 
    specialty: 'Pediatrician', 
    status: 'Available', 
    email: 'jenny.w@merisewa.com',
    phone: '(208) 555-0112',
    experience: '15 Years',
    patients: 2100,
    imgUrl: 'https://picsum.photos/200/200?random=22' 
  },
  { 
    id: 'DR-005', 
    name: 'Dr. Marvin McKinney', 
    specialty: 'General Surgeon', 
    status: 'Busy', 
    email: 'marvin.m@merisewa.com',
    phone: '(704) 555-0127',
    experience: '20 Years',
    patients: 3400,
    imgUrl: 'https://picsum.photos/200/200?random=23' 
  },
];

const Doctors: React.FC = () => {
  const [doctors, setDoctors] = useState<Doctor[]>(MOCK_DOCTORS);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [specialtyFilter, setSpecialtyFilter] = useState('All');
  const fileInputRef = useRef<HTMLInputElement>(null);

  const initialFormState: Doctor = {
    id: '',
    name: '',
    specialty: 'General',
    status: 'Available',
    email: '',
    phone: '',
    experience: '',
    patients: 0,
    imgUrl: `https://picsum.photos/200/200?random=${Math.floor(Math.random() * 100)}`
  };

  const [formData, setFormData] = useState<Doctor>(initialFormState);

  const handleOpenModal = (doctor?: Doctor) => {
    if (doctor) {
      setEditingId(doctor.id);
      setFormData({ ...doctor });
    } else {
      setEditingId(null);
      setFormData({
        ...initialFormState,
        id: `DR-${Math.floor(Math.random() * 1000).toString().padStart(3, '0')}`
      });
    }
    setIsModalOpen(true);
  };

  const handleImageUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        setFormData(prev => ({ ...prev, imgUrl: reader.result as string }));
      };
      reader.readAsDataURL(file);
    }
  };

  const handleSave = () => {
    if (editingId) {
      setDoctors(doctors.map(d => d.id === editingId ? formData : d));
    } else {
      setDoctors([formData, ...doctors]);
    }
    setIsModalOpen(false);
  };

  const handleDelete = (id: string) => {
    if (confirm('Are you sure you want to remove this doctor profile?')) {
      setDoctors(doctors.filter(d => d.id !== id));
    }
  };

  const filteredDoctors = doctors.filter(d => {
    const matchesSearch = d.name.toLowerCase().includes(searchTerm.toLowerCase()) || 
                          d.specialty.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesSpecialty = specialtyFilter === 'All' || d.specialty === specialtyFilter;
    return matchesSearch && matchesSpecialty;
  });

  const getStatusColor = (status: string) => {
    switch(status) {
      case 'Available': return 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400';
      case 'In Surgery': return 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400';
      case 'On Leave': return 'bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-400';
      case 'Busy': return 'bg-orange-100 text-orange-700 dark:bg-orange-900/30 dark:text-orange-400';
      default: return 'bg-blue-100 text-blue-700';
    }
  };

  const specialties = ['All', ...Array.from(new Set(doctors.map(d => d.specialty)))];

  return (
    <div className="max-w-7xl mx-auto space-y-8 p-2">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
           <h2 className="text-2xl font-bold text-slate-800 dark:text-white">Doctor Management</h2>
           <p className="text-slate-500 dark:text-slate-400">Manage medical staff profiles and availability</p>
        </div>
        <button 
          onClick={() => handleOpenModal()}
          className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2.5 rounded-xl font-medium shadow-lg shadow-blue-200 dark:shadow-none transition-all flex items-center gap-2"
        >
          <Plus size={20} />
          Add New Doctor
        </button>
      </div>

      {/* Filters */}
      <div className="bg-white dark:bg-slate-900 p-4 rounded-2xl border border-slate-100 dark:border-slate-800 shadow-sm flex flex-col sm:flex-row items-center gap-4 transition-colors">
        <div className="relative flex-1 w-full">
          <Search size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
          <input 
            type="text" 
            placeholder="Search doctors by name or specialty..." 
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full pl-10 pr-4 py-2 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-400 focus:bg-white dark:focus:bg-slate-900 transition-all text-sm text-slate-800 dark:text-white"
          />
        </div>
        <div className="flex items-center gap-2 w-full sm:w-auto">
           <div className="relative flex-1 sm:flex-none">
             <Filter className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500 pointer-events-none" size={16} />
             <select
               value={specialtyFilter}
               onChange={(e) => setSpecialtyFilter(e.target.value)}
               className="w-full appearance-none pl-10 pr-10 py-2 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300 rounded-xl hover:bg-white dark:hover:bg-slate-900 hover:border-blue-300 focus:outline-none focus:border-blue-500 transition-all text-sm font-medium cursor-pointer"
             >
               {specialties.map(s => <option key={s} value={s}>{s}</option>)}
             </select>
           </div>
        </div>
      </div>

      {/* Doctors Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
        {filteredDoctors.length === 0 ? (
          <div className="col-span-full py-12 text-center bg-white dark:bg-slate-900 rounded-2xl border border-slate-100 dark:border-slate-800 border-dashed">
            <div className="bg-slate-50 dark:bg-slate-800 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
              <Stethoscope className="text-slate-400" size={32} />
            </div>
            <h3 className="text-lg font-medium text-slate-900 dark:text-white">No doctors found</h3>
            <p className="text-slate-500 dark:text-slate-400">Try adjusting your filters or add a new doctor.</p>
          </div>
        ) : (
          filteredDoctors.map(doctor => (
            <div key={doctor.id} className="bg-white dark:bg-slate-900 rounded-2xl border border-slate-100 dark:border-slate-800 shadow-sm hover:shadow-lg transition-all overflow-hidden group">
              <div className="p-6">
                <div className="flex justify-between items-start mb-6">
                  <div className="relative">
                    <img 
                      src={doctor.imgUrl} 
                      alt={doctor.name} 
                      className="w-20 h-20 rounded-2xl object-cover shadow-sm"
                    />
                    <span className={`absolute -bottom-1 -right-1 w-5 h-5 border-2 border-white dark:border-slate-900 rounded-full flex items-center justify-center ${
                      doctor.status === 'Available' ? 'bg-green-500' : 
                      doctor.status === 'In Surgery' ? 'bg-red-500' : 
                      doctor.status === 'Busy' ? 'bg-orange-500' : 'bg-slate-400'
                    }`}>
                      {doctor.status === 'Available' && <CheckCircle size={10} className="text-white" />}
                      {doctor.status === 'In Surgery' && <Stethoscope size={10} className="text-white" />}
                      {doctor.status === 'Busy' && <Clock size={10} className="text-white" />}
                      {doctor.status === 'On Leave' && <XCircle size={10} className="text-white" />}
                    </span>
                  </div>
                  <div className="flex gap-2">
                     <button 
                       onClick={() => handleOpenModal(doctor)}
                       className="p-2 text-slate-400 hover:text-blue-600 dark:hover:text-blue-400 hover:bg-blue-50 dark:hover:bg-slate-800 rounded-lg transition-colors"
                     >
                       <Edit2 size={18} />
                     </button>
                     <button 
                       onClick={() => handleDelete(doctor.id)}
                       className="p-2 text-slate-400 hover:text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-lg transition-colors"
                     >
                       <Trash2 size={18} />
                     </button>
                  </div>
                </div>

                <div>
                  <h3 className="text-lg font-bold text-slate-800 dark:text-white mb-1">{doctor.name}</h3>
                  <p className="text-blue-600 dark:text-blue-400 text-sm font-medium mb-4">{doctor.specialty}</p>
                  
                  <div className="grid grid-cols-2 gap-4 mb-6">
                    <div className="bg-slate-50 dark:bg-slate-800 p-3 rounded-xl">
                       <p className="text-xs text-slate-500 dark:text-slate-400 mb-1">Experience</p>
                       <p className="font-semibold text-slate-700 dark:text-slate-200">{doctor.experience}</p>
                    </div>
                    <div className="bg-slate-50 dark:bg-slate-800 p-3 rounded-xl">
                       <p className="text-xs text-slate-500 dark:text-slate-400 mb-1">Patients</p>
                       <p className="font-semibold text-slate-700 dark:text-slate-200">{doctor.patients}+</p>
                    </div>
                  </div>

                  <div className="space-y-3">
                    <div className="flex items-center gap-3 text-sm text-slate-600 dark:text-slate-400">
                      <Mail size={16} className="text-slate-400" />
                      <span className="truncate">{doctor.email || 'N/A'}</span>
                    </div>
                    <div className="flex items-center gap-3 text-sm text-slate-600 dark:text-slate-400">
                      <Phone size={16} className="text-slate-400" />
                      <span>{doctor.phone || 'N/A'}</span>
                    </div>
                  </div>
                </div>
              </div>
              <div className="bg-slate-50 dark:bg-slate-800/50 p-4 border-t border-slate-100 dark:border-slate-800 flex justify-between items-center">
                 <span className={`px-2.5 py-1 rounded-full text-xs font-bold ${getStatusColor(doctor.status)}`}>
                   {doctor.status}
                 </span>
                 <button className="text-sm font-medium text-slate-600 dark:text-slate-300 hover:text-blue-600 dark:hover:text-blue-400 transition-colors">
                   View Schedule
                 </button>
              </div>
            </div>
          ))
        )}
      </div>

      {/* Modal */}
      {isModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
          <div className="bg-white dark:bg-slate-900 rounded-2xl shadow-2xl w-full max-w-2xl overflow-hidden flex flex-col max-h-[90vh] transition-colors">
            <div className="bg-slate-50 dark:bg-slate-950 border-b border-slate-100 dark:border-slate-800 p-6 flex justify-between items-center">
               <h3 className="text-xl font-bold text-slate-800 dark:text-white">
                 {editingId ? 'Edit Doctor Profile' : 'Add New Doctor'}
               </h3>
               <button 
                 onClick={() => setIsModalOpen(false)}
                 className="text-slate-400 hover:bg-slate-200 dark:hover:bg-slate-800 p-2 rounded-full transition-colors"
               >
                 <X size={20} />
               </button>
            </div>
            
            <div className="flex-1 overflow-y-auto p-6 space-y-6">
              {/* Profile Image & Basic Info */}
              <div className="flex flex-col md:flex-row gap-6">
                 <div className="flex flex-col items-center gap-3">
                    <div className="relative group cursor-pointer" onClick={() => fileInputRef.current?.click()}>
                      <div className="w-24 h-24 rounded-2xl overflow-hidden border-4 border-slate-100 dark:border-slate-700 shadow-sm relative">
                        <img 
                          src={formData.imgUrl || "https://via.placeholder.com/200"} 
                          alt="Doctor" 
                          className="w-full h-full object-cover"
                        />
                        <div className="absolute inset-0 bg-black/40 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity">
                          <Camera className="text-white" size={24} />
                        </div>
                      </div>
                    </div>
                    <p className="text-xs text-slate-500 dark:text-slate-400 font-medium">Upload Photo</p>
                    <input 
                      type="file" 
                      ref={fileInputRef} 
                      className="hidden" 
                      accept="image/*" 
                      onChange={handleImageUpload} 
                    />
                 </div>

                 <div className="flex-1 space-y-4">
                    <div>
                      <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Full Name</label>
                      <input 
                        type="text" 
                        value={formData.name}
                        onChange={(e) => setFormData({...formData, name: e.target.value})}
                        className="w-full bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl px-4 py-2.5 focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white"
                        placeholder="Dr. Name"
                      />
                    </div>
                    <div className="grid grid-cols-2 gap-4">
                       <div>
                         <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Specialty</label>
                         <select
                           value={formData.specialty}
                           onChange={(e) => setFormData({...formData, specialty: e.target.value})}
                           className="w-full bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl px-4 py-2.5 focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white"
                         >
                           <option>General</option>
                           <option>Cardiologist</option>
                           <option>Neurologist</option>
                           <option>Orthopedic</option>
                           <option>Pediatrician</option>
                           <option>Surgeon</option>
                           <option>Dermatologist</option>
                         </select>
                       </div>
                       <div>
                         <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Status</label>
                         <select
                           value={formData.status}
                           onChange={(e) => setFormData({...formData, status: e.target.value as any})}
                           className="w-full bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl px-4 py-2.5 focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white"
                         >
                           <option>Available</option>
                           <option>In Surgery</option>
                           <option>Busy</option>
                           <option>On Leave</option>
                         </select>
                       </div>
                    </div>
                 </div>
              </div>

              <div className="h-px bg-slate-100 dark:bg-slate-800" />

              {/* Detailed Info */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                 <div>
                    <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Email</label>
                    <div className="relative">
                      <Mail className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" size={16} />
                      <input 
                        type="email" 
                        value={formData.email}
                        onChange={(e) => setFormData({...formData, email: e.target.value})}
                        className="w-full pl-10 pr-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white"
                        placeholder="email@hospital.com"
                      />
                    </div>
                 </div>
                 <div>
                    <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Phone</label>
                    <div className="relative">
                      <Phone className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" size={16} />
                      <input 
                        type="tel" 
                        value={formData.phone}
                        onChange={(e) => setFormData({...formData, phone: e.target.value})}
                        className="w-full pl-10 pr-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white"
                        placeholder="(555) 000-0000"
                      />
                    </div>
                 </div>
                 <div>
                    <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Experience</label>
                    <div className="relative">
                      <Briefcase className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" size={16} />
                      <input 
                        type="text" 
                        value={formData.experience}
                        onChange={(e) => setFormData({...formData, experience: e.target.value})}
                        className="w-full pl-10 pr-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white"
                        placeholder="e.g. 5 Years"
                      />
                    </div>
                 </div>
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
                {editingId ? 'Save Changes' : 'Add Doctor'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Doctors;
