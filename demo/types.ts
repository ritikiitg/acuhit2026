
export interface StatMetric {
  title: string;
  value: string;
  trend: number;
  trendLabel: string; // e.g., "vs last month"
  iconName: 'users' | 'calendar' | 'activity' | 'bed';
  color: 'blue' | 'green' | 'purple' | 'orange';
}

export interface Patient {
  id: string;
  name: string;
  age?: number;
  gender?: string;
  phone?: string;
  email?: string;
  diagnosis: string;
  status: 'Recovered' | 'On Treatment' | 'Admitted' | 'Awaiting Surgery';
  admissionDate: string;
  doctor: string;
  imgUrl: string;
}

export interface Doctor {
  id: string;
  name: string;
  specialty: string;
  status: 'Available' | 'In Surgery' | 'On Leave' | 'Busy';
  imgUrl: string;
  email?: string;
  phone?: string;
  experience?: string;
  patients?: number;
  about?: string;
}

export interface InventoryItem {
  id: string;
  name: string;
  category: string;
  stock: number;
  unit: string; // e.g., 'Tablets', 'Bottles'
  price: number;
  expiryDate: string;
  status: 'In Stock' | 'Low Stock' | 'Out of Stock';
  manufacturer: string;
}

export interface ChartDataPoint {
  name: string;
  inpatient: number;
  outpatient: number;
}

export interface DepartmentData {
  name: string;
  value: number;
  color: string;
}

export interface Medicine {
  name: string;
  dosage: string;
  frequency: string;
  duration: string;
}

export interface Prescription {
  id: string;
  patientName: string;
  age: number;
  gender: 'Male' | 'Female' | 'Other';
  diagnosis: string;
  medicines: Medicine[];
  date: string;
  status: 'Active' | 'Completed' | 'Discontinued';
  doctorName: string;
}

export interface Appointment {
  id: string;
  patientName: string;
  patientId?: string;
  doctorName: string;
  specialty: string;
  date: string;
  time: string;
  type: 'Check-up' | 'Consultation' | 'Surgery' | 'Emergency' | 'Follow-up';
  status: 'Scheduled' | 'Confirmed' | 'Completed' | 'Cancelled';
  notes?: string;
  avatarUrl?: string;
}

export interface Notification {
  id: string;
  title: string;
  message: string;
  time: string;
  type: 'info' | 'alert' | 'success';
  read: boolean;
}

export enum ActiveTab {
  DASHBOARD = 'Dashboard',
  PATIENTS = 'Patients',
  APPOINTMENTS = 'Appointments',
  DOCTORS = 'Doctors',
  PHARMACY = 'Pharmacy',
  PRESCRIPTIONS = 'Prescriptions',
  MESSAGES = 'Messages',
  SETTINGS = 'Settings',
}
