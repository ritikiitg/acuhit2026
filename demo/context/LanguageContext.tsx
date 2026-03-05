
import React, { createContext, useContext, useState, useEffect } from 'react';

export type Language = 'en' | 'fr' | 'es' | 'hi' | 'bn' | 'ta' | 'te';

interface LanguageContextType {
  language: Language;
  setLanguage: (lang: Language) => void;
  t: (key: string) => string;
}

const translations: Record<Language, Record<string, string>> = {
  en: {
    'Dashboard': 'Dashboard',
    'Patients': 'Patients',
    'Appointments': 'Appointments',
    'Doctors': 'Doctors',
    'Prescriptions': 'Prescriptions',
    'Messages': 'Messages',
    'Settings': 'Settings',
    'Pharmacy': 'Pharmacy',
    'Sign Out': 'Sign Out',
    'Main Menu': 'Main Menu',
    'Management': 'Management',
    'Session': 'Session',
    'Welcome back': 'Welcome back',
    'Search...': 'Search...',
    'My Profile': 'My Profile',
    'Help & Support': 'Help & Support',
    'Available Doctors': 'Available Doctors',
    'Recent Admissions': 'Recent Admissions',
    'Patient Overview': 'Patient Overview',
    'My Account': 'My Account',
    'Login & Security': 'Login & Security',
    'Notifications': 'Notifications',
    'Preferences': 'Preferences',
    'Save Changes': 'Save Changes'
  },
  fr: {
    'Dashboard': 'Tableau de bord',
    'Patients': 'Patients',
    'Appointments': 'Rendez-vous',
    'Doctors': 'Médecins',
    'Prescriptions': 'Ordonnances',
    'Messages': 'Messages',
    'Settings': 'Paramètres',
    'Pharmacy': 'Pharmacie',
    'Sign Out': 'Déconnexion',
    'Main Menu': 'Menu Principal',
    'Management': 'Gestion',
    'Session': 'Session',
    'Welcome back': 'Bon retour',
    'Search...': 'Rechercher...',
    'My Profile': 'Mon Profil',
    'Help & Support': 'Aide & Support',
    'Available Doctors': 'Médecins Disponibles',
    'Recent Admissions': 'Admissions Récentes',
    'Patient Overview': 'Aperçu des Patients',
    'My Account': 'Mon Compte',
    'Login & Security': 'Connexion et Sécurité',
    'Notifications': 'Notifications',
    'Preferences': 'Préférences',
    'Save Changes': 'Enregistrer les modifications'
  },
  es: {
    'Dashboard': 'Panel',
    'Patients': 'Pacientes',
    'Appointments': 'Citas',
    'Doctors': 'Doctores',
    'Prescriptions': 'Recetas',
    'Messages': 'Mensajes',
    'Settings': 'Configuración',
    'Pharmacy': 'Farmacia',
    'Sign Out': 'Cerrar Sesión',
    'Main Menu': 'Menú Principal',
    'Management': 'Gestión',
    'Session': 'Sesión',
    'Welcome back': 'Bienvenido de nuevo',
    'Search...': 'Buscar...',
    'My Profile': 'Mi Perfil',
    'Help & Support': 'Ayuda y Soporte',
    'Available Doctors': 'Doctores Disponibles',
    'Recent Admissions': 'Admisiones Recientes',
    'Patient Overview': 'Resumen de Pacientes',
    'My Account': 'Mi Cuenta',
    'Login & Security': 'Inicio de sesión y seguridad',
    'Notifications': 'Notificaciones',
    'Preferences': 'Preferencias',
    'Save Changes': 'Guardar cambios'
  },
  hi: {
    'Dashboard': 'डैशबोर्ड',
    'Patients': 'मरीज',
    'Appointments': 'अपॉइंटमेंट्स',
    'Doctors': 'डॉक्टर्स',
    'Prescriptions': 'पर्चे',
    'Messages': 'संदेश',
    'Settings': 'सेटिंग्स',
    'Pharmacy': 'फार्मेसी',
    'Sign Out': 'साइन आउट',
    'Main Menu': 'मुख्य मेनू',
    'Management': 'प्रबंधन',
    'Session': 'सत्र',
    'Welcome back': 'वापसी पर स्वागत है',
    'Search...': 'खोजें...',
    'My Profile': 'मेरी प्रोफाइल',
    'Help & Support': 'सहायता',
    'Available Doctors': 'उपलब्ध डॉक्टर्स',
    'Recent Admissions': 'हाल की भर्तियां',
    'Patient Overview': 'मरीजों का अवलोकन',
    'My Account': 'मेरा खाता',
    'Login & Security': 'लॉगिन और सुरक्षा',
    'Notifications': 'सूचनाएं',
    'Preferences': 'प्राथमिकताएं',
    'Save Changes': 'परिवर्तन सहेजें'
  },
  bn: {
    'Dashboard': 'ড্যাশবোর্ড',
    'Patients': 'রোগী',
    'Appointments': 'অ্যাপয়েন্টমেন্ট',
    'Doctors': 'ডাক্তার',
    'Prescriptions': 'প্রেসক্রিপশন',
    'Messages': 'বার্তা',
    'Settings': 'সেটিংস',
    'Pharmacy': 'ফার্মেসি',
    'Sign Out': 'সাইন আউট',
    'Main Menu': 'প্রধান মেনু',
    'Management': 'ব্যবস্থাপনা',
    'Session': 'সেশন',
    'Welcome back': 'স্বাগতম',
    'Search...': 'অনুসন্ধান...',
    'My Profile': 'আমার প্রোফাইল',
    'Help & Support': 'সাহায্য',
    'Available Doctors': 'উপলব্ধ ডাক্তার',
    'Recent Admissions': 'সাম্প্রতিক ভর্তি',
    'Patient Overview': 'রোগীর ওভারভিউ',
    'My Account': 'আমার অ্যাকাউন্ট',
    'Login & Security': 'লগইন এবং নিরাপত্তা',
    'Notifications': 'বিজ্ঞপ্তি',
    'Preferences': 'পছন্দসমূহ',
    'Save Changes': 'পরিবর্তন সংরক্ষণ করুন'
  },
  ta: {
    'Dashboard': 'முகப்பு',
    'Patients': 'நோயாளிகள்',
    'Appointments': 'நியமனங்கள்',
    'Doctors': 'மருத்துவர்கள்',
    'Prescriptions': 'மருந்துச்சீட்டுகள்',
    'Messages': 'செய்திகள்',
    'Settings': 'அமைப்புகள்',
    'Pharmacy': 'மருந்தகம்',
    'Sign Out': 'வெளியேறு',
    'Main Menu': 'முதன்மை பட்டி',
    'Management': 'மேலாண்மை',
    'Session': 'அமர்வு',
    'Welcome back': 'நல்வரவு',
    'Search...': 'தேடு...',
    'My Profile': 'என் சுயவிவரம்',
    'Help & Support': 'உதவி',
    'Available Doctors': 'கிடைக்கும் மருத்துவர்கள்',
    'Recent Admissions': 'சமீபத்திய சேர்க்கைகள்',
    'Patient Overview': 'நோயாளி கண்ணோட்டம்',
    'My Account': 'என் கணக்கு',
    'Login & Security': 'உள்நுழைவு & பாதுகாப்பு',
    'Notifications': 'அறிவிப்புகள்',
    'Preferences': 'விருப்பத்தேர்வுகள்',
    'Save Changes': 'சேமிக்க'
  },
  te: {
    'Dashboard': 'డాష్‌బోర్డ్',
    'Patients': 'రోగులు',
    'Appointments': 'అపాయింట్‌మెంట్లు',
    'Doctors': 'వైద్యులు',
    'Prescriptions': 'ప్రిస్క్రిప్షన్లు',
    'Messages': 'సందేశాలు',
    'Settings': 'సెట్టింగ్‌లు',
    'Pharmacy': 'ఫార్మసీ',
    'Sign Out': 'సైన్ అవుట్',
    'Main Menu': 'ప్రధాన మెనూ',
    'Management': 'నిర్వహణ',
    'Session': 'సెషన్',
    'Welcome back': 'స్వాగతం',
    'Search...': 'శోధించు...',
    'My Profile': 'నా ప్రొఫైల్',
    'Help & Support': 'సహాయం',
    'Available Doctors': 'అందుబాటులో ఉన్న వైద్యులు',
    'Recent Admissions': 'ఇటీవలి చేరికలు',
    'Patient Overview': 'రోగి అవలోకనం',
    'My Account': 'నా ఖాతా',
    'Login & Security': 'లాగిన్ & భద్రత',
    'Notifications': 'నోటిఫికేషన్లు',
    'Preferences': 'ప్రాధాన్యతలు',
    'Save Changes': 'మార్పులను భద్రపరచండి'
  }
};

const LanguageContext = createContext<LanguageContextType | undefined>(undefined);

export const LanguageProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [language, setLanguage] = useState<Language>(() => {
    return (localStorage.getItem('language') as Language) || 'en';
  });

  useEffect(() => {
    localStorage.setItem('language', language);
    // You could also dynamically set the HTML lang attribute here
    document.documentElement.lang = language;
  }, [language]);

  const t = (key: string): string => {
    return translations[language][key] || key;
  };

  return (
    <LanguageContext.Provider value={{ language, setLanguage, t }}>
      {children}
    </LanguageContext.Provider>
  );
};

export const useLanguage = () => {
  const context = useContext(LanguageContext);
  if (context === undefined) {
    throw new Error('useLanguage must be used within a LanguageProvider');
  }
  return context;
};
