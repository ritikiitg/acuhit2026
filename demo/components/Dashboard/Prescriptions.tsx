
import React, { useState } from 'react';
import { 
  Plus, 
  Search, 
  Filter, 
  FileText, 
  Trash2, 
  Printer, 
  X,
  Pill,
  Calendar,
  User,
  ChevronDown
} from 'lucide-react';
import { Prescription, Medicine } from '../../types';

const MOCK_PRESCRIPTIONS: Prescription[] = [
  {
    id: 'RX-2025-001',
    patientName: 'Jane Cooper',
    age: 32,
    gender: 'Female',
    diagnosis: 'Acute Migraine',
    medicines: [
      { name: 'Sumatriptan', dosage: '50mg', frequency: '1 tablet', duration: '5 days' },
      { name: 'Naproxen', dosage: '500mg', frequency: 'Twice daily', duration: '5 days' }
    ],
    date: 'Mar 22, 2025',
    status: 'Active',
    doctorName: 'Dr. Robert Fox'
  },
  {
    id: 'RX-2025-002',
    patientName: 'Guy Hawkins',
    age: 45,
    gender: 'Male',
    diagnosis: 'Hypertension',
    medicines: [
      { name: 'Lisinopril', dosage: '10mg', frequency: 'Once daily', duration: '30 days' }
    ],
    date: 'Mar 21, 2025',
    status: 'Active',
    doctorName: 'Dr. Esther Howard'
  }
];

const Prescriptions: React.FC = () => {
  const [prescriptions, setPrescriptions] = useState<Prescription[]>(MOCK_PRESCRIPTIONS);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [statusFilter, setStatusFilter] = useState<'All' | 'Active' | 'Completed' | 'Discontinued'>('All');
  
  // Form State
  const initialFormState = {
    patientName: '',
    age: '',
    gender: 'Male',
    diagnosis: '',
    medicines: [{ name: '', dosage: '', frequency: '', duration: '' }]
  };
  const [formData, setFormData] = useState(initialFormState);

  const handleOpenModal = (prescription?: Prescription) => {
    if (prescription) {
      setEditingId(prescription.id);
      setFormData({
        patientName: prescription.patientName,
        age: prescription.age.toString(),
        gender: prescription.gender,
        diagnosis: prescription.diagnosis,
        medicines: prescription.medicines.map(m => ({...m}))
      });
    } else {
      setEditingId(null);
      setFormData(initialFormState);
    }
    setIsModalOpen(true);
  };

  const handleAddMedicine = () => {
    setFormData({
      ...formData,
      medicines: [...formData.medicines, { name: '', dosage: '', frequency: '', duration: '' }]
    });
  };

  const handleRemoveMedicine = (index: number) => {
    const newMeds = [...formData.medicines];
    newMeds.splice(index, 1);
    setFormData({ ...formData, medicines: newMeds });
  };

  const handleMedicineChange = (index: number, field: keyof Medicine, value: string) => {
    const newMeds = [...formData.medicines];
    // @ts-ignore
    newMeds[index][field] = value;
    setFormData({ ...formData, medicines: newMeds });
  };

  const handleSave = () => {
    const newPrescription: Prescription = {
      id: editingId || `RX-2025-${Math.floor(Math.random() * 1000)}`,
      patientName: formData.patientName,
      age: parseInt(formData.age) || 0,
      gender: formData.gender as 'Male' | 'Female',
      diagnosis: formData.diagnosis,
      medicines: formData.medicines as Medicine[],
      date: new Date().toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' }),
      status: 'Active',
      doctorName: 'Dr. Robert Fox' // Default to current user
    };

    if (editingId) {
      setPrescriptions(prescriptions.map(p => p.id === editingId ? newPrescription : p));
    } else {
      setPrescriptions([newPrescription, ...prescriptions]);
    }
    setIsModalOpen(false);
  };

  const filteredPrescriptions = prescriptions.filter(p => {
    if (statusFilter === 'All') return true;
    return p.status === statusFilter;
  });

  return (
    <div className="max-w-7xl mx-auto space-y-8 p-2">
      {/* Header Actions */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
           <h2 className="text-2xl font-bold text-slate-800 dark:text-white">Prescriptions</h2>
           <p className="text-slate-500 dark:text-slate-400">Manage and track patient medication history</p>
        </div>
        <button 
          onClick={() => handleOpenModal()}
          className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2.5 rounded-xl font-medium shadow-lg shadow-blue-200 dark:shadow-none transition-all flex items-center gap-2"
        >
          <Plus size={20} />
          Create Prescription
        </button>
      </div>

      {/* Filters */}
      <div className="bg-white dark:bg-slate-900 p-4 rounded-2xl border border-slate-100 dark:border-slate-800 shadow-sm flex flex-col sm:flex-row items-center gap-4 transition-colors">
        <div className="relative flex-1 w-full">
          <Search size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
          <input 
            type="text" 
            placeholder="Search patient name or ID..." 
            className="w-full pl-10 pr-4 py-2 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-400 focus:bg-white dark:focus:bg-slate-900 transition-all text-sm text-slate-800 dark:text-white"
          />
        </div>
        <div className="flex items-center gap-2 w-full sm:w-auto">
          {/* Status Filter Dropdown */}
          <div className="relative flex-1 sm:flex-none">
            <Filter className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500 pointer-events-none" size={16} />
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value as any)}
              className="w-full appearance-none pl-10 pr-10 py-2 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300 rounded-xl hover:bg-white dark:hover:bg-slate-900 hover:border-blue-300 focus:outline-none focus:border-blue-500 transition-all text-sm font-medium cursor-pointer"
            >
              <option value="All">All Status</option>
              <option value="Active">Active</option>
              <option value="Completed">Completed</option>
              <option value="Discontinued">Discontinued</option>
            </select>
            <ChevronDown className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 pointer-events-none" size={16} />
          </div>

          <button className="flex-1 sm:flex-none flex items-center justify-center gap-2 px-4 py-2 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300 rounded-xl hover:bg-white dark:hover:bg-slate-900 hover:border-blue-300 transition-all text-sm font-medium">
            <Calendar size={16} /> Date
          </button>
        </div>
      </div>

      {/* Prescriptions List */}
      <div className="grid grid-cols-1 gap-4">
        {filteredPrescriptions.length === 0 ? (
          <div className="text-center py-12 bg-white dark:bg-slate-900 rounded-2xl border border-slate-100 dark:border-slate-800 border-dashed">
            <div className="bg-slate-50 dark:bg-slate-800 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
              <Pill className="text-slate-400" size={32} />
            </div>
            <h3 className="text-lg font-medium text-slate-900 dark:text-white">No prescriptions found</h3>
            <p className="text-slate-500 dark:text-slate-400">Try adjusting your filters or create a new prescription.</p>
          </div>
        ) : (
          filteredPrescriptions.map((p) => (
            <div key={p.id} className="bg-white dark:bg-slate-900 rounded-2xl border border-slate-100 dark:border-slate-800 shadow-sm p-5 hover:shadow-md transition-all group">
              <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
                
                {/* Patient Info */}
                <div className="flex items-start gap-4 min-w-[200px]">
                  <div className="bg-blue-50 dark:bg-blue-900/20 p-3 rounded-xl">
                    <User className="text-blue-600 dark:text-blue-400" size={24} />
                  </div>
                  <div>
                    <h3 className="font-bold text-slate-800 dark:text-white text-lg">{p.patientName}</h3>
                    <div className="flex items-center gap-2 text-sm text-slate-500 dark:text-slate-400 mt-1">
                      <span>{p.age} yrs</span>
                      <span>•</span>
                      <span>{p.gender}</span>
                      <span>•</span>
                      <span className="text-blue-600 dark:text-blue-400 font-medium">{p.id}</span>
                    </div>
                  </div>
                </div>

                {/* Diagnosis & Doctor */}
                <div className="flex-1 grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <p className="text-xs text-slate-400 uppercase font-semibold tracking-wider">Diagnosis</p>
                    <p className="font-medium text-slate-700 dark:text-slate-200">{p.diagnosis}</p>
                  </div>
                  <div>
                    <p className="text-xs text-slate-400 uppercase font-semibold tracking-wider">Prescribed By</p>
                    <p className="font-medium text-slate-700 dark:text-slate-200">{p.doctorName}</p>
                  </div>
                </div>

                {/* Medicines Preview */}
                <div className="flex-1">
                  <p className="text-xs text-slate-400 uppercase font-semibold tracking-wider mb-2">Medications ({p.medicines.length})</p>
                  <div className="flex flex-wrap gap-2">
                    {p.medicines.map((m, idx) => (
                      <span key={idx} className="inline-flex items-center gap-1 px-2 py-1 bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg text-xs font-medium text-slate-600 dark:text-slate-300">
                        <Pill size={12} /> {m.name}
                      </span>
                    ))}
                  </div>
                </div>

                {/* Actions */}
                <div className="flex items-center gap-3 border-t lg:border-t-0 lg:border-l border-slate-100 dark:border-slate-800 pt-4 lg:pt-0 lg:pl-6">
                  <div className="text-right mr-4 hidden lg:block">
                    <p className="text-xs text-slate-400">{p.date}</p>
                    <span className={`text-xs font-bold px-2 py-0.5 rounded-full mt-1 inline-block 
                      ${p.status === 'Active' ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400' : ''}
                      ${p.status === 'Completed' ? 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400' : ''}
                      ${p.status === 'Discontinued' ? 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400' : ''}
                    `}>
                      {p.status}
                    </span>
                  </div>
                  <button className="p-2 text-slate-400 hover:text-blue-600 dark:hover:text-blue-400 hover:bg-blue-50 dark:hover:bg-slate-800 rounded-lg transition-colors" title="Print">
                    <Printer size={20} />
                  </button>
                  <button 
                    onClick={() => handleOpenModal(p)}
                    className="p-2 text-slate-400 hover:text-blue-600 dark:hover:text-blue-400 hover:bg-blue-50 dark:hover:bg-slate-800 rounded-lg transition-colors" 
                    title="Edit"
                  >
                    <FileText size={20} />
                  </button>
                </div>

              </div>
            </div>
          ))
        )}
      </div>

      {/* Create/Edit Modal */}
      {isModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
          <div className="bg-white dark:bg-slate-900 rounded-2xl shadow-2xl w-full max-w-4xl overflow-hidden flex flex-col max-h-[90vh] transition-colors">
            {/* Modal Header */}
            <div className="bg-slate-50 dark:bg-slate-950 border-b border-slate-100 dark:border-slate-800 p-6 flex justify-between items-center">
               <h3 className="text-xl font-bold text-slate-800 dark:text-white">
                 {editingId ? 'Edit Prescription' : 'New Prescription'}
               </h3>
               <button 
                 onClick={() => setIsModalOpen(false)}
                 className="text-slate-400 hover:bg-slate-200 dark:hover:bg-slate-800 p-2 rounded-full transition-colors"
               >
                 <X size={20} />
               </button>
            </div>

            {/* Modal Body */}
            <div className="flex-1 overflow-y-auto p-6 space-y-8">
              
              {/* Patient Details */}
              <section className="space-y-4">
                <h4 className="text-sm font-bold text-slate-900 dark:text-white uppercase tracking-wider flex items-center gap-2">
                  <User size={16} className="text-blue-600 dark:text-blue-400" /> Patient Details
                </h4>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Full Name</label>
                    <input 
                      type="text" 
                      value={formData.patientName}
                      onChange={(e) => setFormData({...formData, patientName: e.target.value})}
                      className="w-full bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl px-4 py-2.5 focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white"
                      placeholder="e.g. Jane Cooper"
                    />
                  </div>
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Age</label>
                      <input 
                        type="number" 
                        value={formData.age}
                        onChange={(e) => setFormData({...formData, age: e.target.value})}
                        className="w-full bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl px-4 py-2.5 focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Gender</label>
                      <select 
                        value={formData.gender}
                        onChange={(e) => setFormData({...formData, gender: e.target.value})}
                        className="w-full bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl px-4 py-2.5 focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white"
                      >
                        <option>Male</option>
                        <option>Female</option>
                        <option>Other</option>
                      </select>
                    </div>
                  </div>
                  <div className="md:col-span-2">
                    <label className="block text-sm font-medium text-slate-600 dark:text-slate-400 mb-1">Diagnosis</label>
                    <input 
                      type="text" 
                      value={formData.diagnosis}
                      onChange={(e) => setFormData({...formData, diagnosis: e.target.value})}
                      className="w-full bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl px-4 py-2.5 focus:outline-none focus:border-blue-500 text-slate-800 dark:text-white"
                      placeholder="e.g. Acute Migraine"
                    />
                  </div>
                </div>
              </section>

              <div className="h-px bg-slate-100 dark:bg-slate-800" />

              {/* Medicines Table */}
              <section className="space-y-4">
                <div className="flex justify-between items-center mb-2">
                  <h4 className="text-sm font-bold text-slate-900 dark:text-white uppercase tracking-wider flex items-center gap-2">
                    <Pill size={16} className="text-blue-600 dark:text-blue-400" /> Medications
                  </h4>
                </div>

                <div className="border border-slate-200 dark:border-slate-700 rounded-xl overflow-hidden shadow-sm">
                  <div className="overflow-x-auto">
                    <table className="w-full min-w-[600px]">
                      <thead className="bg-slate-50 dark:bg-slate-950 border-b border-slate-200 dark:border-slate-700">
                        <tr>
                          <th className="px-4 py-3 text-left text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider">Drug Name</th>
                          <th className="px-4 py-3 text-left text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider w-32">Dosage</th>
                          <th className="px-4 py-3 text-left text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider w-40">Frequency</th>
                          <th className="px-4 py-3 text-left text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider w-32">Duration</th>
                          <th className="px-4 py-3 w-16"></th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100 dark:divide-slate-800 bg-white dark:bg-slate-900">
                        {formData.medicines.map((med, idx) => (
                          <tr key={idx} className="group">
                            <td className="p-2">
                              <input 
                                type="text" 
                                value={med.name}
                                onChange={(e) => handleMedicineChange(idx, 'name', e.target.value)}
                                placeholder="e.g. Paracetamol"
                                className="w-full bg-slate-50 dark:bg-slate-800 border border-transparent hover:border-slate-200 dark:hover:border-slate-600 focus:border-blue-500 focus:bg-white dark:focus:bg-slate-800 rounded-lg px-3 py-2 outline-none transition-all text-sm text-slate-800 dark:text-white placeholder:text-slate-400"
                              />
                            </td>
                            <td className="p-2">
                              <input 
                                type="text" 
                                value={med.dosage}
                                onChange={(e) => handleMedicineChange(idx, 'dosage', e.target.value)}
                                placeholder="500mg"
                                className="w-full bg-slate-50 dark:bg-slate-800 border border-transparent hover:border-slate-200 dark:hover:border-slate-600 focus:border-blue-500 focus:bg-white dark:focus:bg-slate-800 rounded-lg px-3 py-2 outline-none transition-all text-sm text-slate-800 dark:text-white placeholder:text-slate-400"
                              />
                            </td>
                            <td className="p-2">
                              <input 
                                type="text" 
                                value={med.frequency}
                                onChange={(e) => handleMedicineChange(idx, 'frequency', e.target.value)}
                                placeholder="2x Daily"
                                className="w-full bg-slate-50 dark:bg-slate-800 border border-transparent hover:border-slate-200 dark:hover:border-slate-600 focus:border-blue-500 focus:bg-white dark:focus:bg-slate-800 rounded-lg px-3 py-2 outline-none transition-all text-sm text-slate-800 dark:text-white placeholder:text-slate-400"
                              />
                            </td>
                            <td className="p-2">
                              <input 
                                type="text" 
                                value={med.duration}
                                onChange={(e) => handleMedicineChange(idx, 'duration', e.target.value)}
                                placeholder="5 days"
                                className="w-full bg-slate-50 dark:bg-slate-800 border border-transparent hover:border-slate-200 dark:hover:border-slate-600 focus:border-blue-500 focus:bg-white dark:focus:bg-slate-800 rounded-lg px-3 py-2 outline-none transition-all text-sm text-slate-800 dark:text-white placeholder:text-slate-400"
                              />
                            </td>
                            <td className="p-2 text-center">
                              <button 
                                onClick={() => handleRemoveMedicine(idx)}
                                className="p-2 text-slate-400 hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-900/30 rounded-lg transition-colors opacity-100"
                                title="Remove"
                              >
                                <Trash2 size={16} />
                              </button>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                  
                  {formData.medicines.length === 0 && (
                     <div className="p-8 text-center text-slate-400 text-sm">
                        No medications added.
                     </div>
                  )}

                  <div className="bg-slate-50 dark:bg-slate-950 border-t border-slate-200 dark:border-slate-700 p-3">
                    <button 
                      onClick={handleAddMedicine}
                      className="w-full py-2.5 flex items-center justify-center gap-2 text-sm font-medium text-blue-600 dark:text-blue-400 hover:bg-white dark:hover:bg-slate-800 border border-dashed border-blue-300 dark:border-blue-500/50 hover:border-blue-400 hover:shadow-sm rounded-xl transition-all"
                    >
                      <Plus size={16} /> Add Another Medicine
                    </button>
                  </div>
                </div>
              </section>

            </div>

            {/* Footer */}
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
                Save Prescription
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Prescriptions;
