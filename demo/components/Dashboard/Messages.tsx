
import React, { useState, useRef, useEffect } from 'react';
import { 
  Search, 
  Send, 
  MoreVertical, 
  Phone, 
  Video, 
  Image as ImageIcon, 
  Paperclip, 
  Smile, 
  CheckCheck,
  ArrowLeft,
  FileText,
  Download
} from 'lucide-react';

interface Message {
  id: string;
  senderId: string;
  text?: string;
  fileUrl?: string;
  fileName?: string;
  type: 'text' | 'image' | 'file';
  timestamp: string;
  isMe: boolean;
  status: 'sent' | 'delivered' | 'read';
}

interface Contact {
  id: string;
  name: string;
  role: string;
  avatar: string;
  status: 'online' | 'offline' | 'busy';
  lastMessage: string;
  lastMessageTime: string;
  unreadCount: number;
}

const MOCK_CONTACTS: Contact[] = [
  {
    id: '1',
    name: 'Dr. Esther Howard',
    role: 'Orthopedic',
    avatar: 'https://picsum.photos/40/40?random=4',
    status: 'online',
    lastMessage: 'The patient needs an MRI scan asap.',
    lastMessageTime: '10:30 AM',
    unreadCount: 2,
  },
  {
    id: '2',
    name: 'Nurse Jack',
    role: 'Head Nurse',
    avatar: 'https://picsum.photos/40/40?random=20',
    status: 'busy',
    lastMessage: 'Shift schedule has been updated.',
    lastMessageTime: 'Yesterday',
    unreadCount: 1,
  },
  {
    id: '3',
    name: 'Dr. Albert Flores',
    role: 'Cardiologist',
    avatar: 'https://picsum.photos/40/40?random=5',
    status: 'offline',
    lastMessage: 'Thanks for the referral!',
    lastMessageTime: 'Yesterday',
    unreadCount: 0,
  },
  {
    id: '4',
    name: 'Pharmacy Support',
    role: 'Admin',
    avatar: 'https://picsum.photos/40/40?random=30',
    status: 'online',
    lastMessage: 'Inventory restocked for antibiotics.',
    lastMessageTime: 'Mar 20',
    unreadCount: 0,
  }
];

const INITIAL_MESSAGES: Record<string, Message[]> = {
  '1': [
    { id: 'm1', senderId: '1', text: 'Hi Dr. Robert, regarding patient Jane Cooper.', type: 'text', timestamp: '10:28 AM', isMe: false, status: 'read' },
    { id: 'm2', senderId: '1', text: 'The patient needs an MRI scan asap.', type: 'text', timestamp: '10:30 AM', isMe: false, status: 'read' },
  ],
  '2': [
    { id: 'm3', senderId: '2', text: 'Hello Doctor, just sending the weekly report.', type: 'text', timestamp: 'Yesterday', isMe: false, status: 'read' },
    { id: 'm4', senderId: 'me', text: 'Thanks Jack, I will take a look.', type: 'text', timestamp: 'Yesterday', isMe: true, status: 'read' },
    { id: 'm5', senderId: '2', text: 'Shift schedule has been updated.', type: 'text', timestamp: 'Yesterday', isMe: false, status: 'read' },
  ],
  '3': [
    { id: 'm6', senderId: 'me', text: 'Sent over the patient files.', type: 'text', timestamp: 'Yesterday', isMe: true, status: 'read' },
    { id: 'm7', senderId: '3', text: 'Thanks for the referral!', type: 'text', timestamp: 'Yesterday', isMe: false, status: 'read' },
  ],
  '4': [
     { id: 'm8', senderId: '4', text: 'Inventory restocked for antibiotics.', type: 'text', timestamp: 'Mar 20', isMe: false, status: 'read' }
  ]
};

const Messages: React.FC = () => {
  const [selectedContactId, setSelectedContactId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Record<string, Message[]>>(INITIAL_MESSAGES);
  const [inputText, setInputText] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const imageInputRef = useRef<HTMLInputElement>(null);
  
  const [contacts, setContacts] = useState(MOCK_CONTACTS);

  const activeContact = contacts.find(c => c.id === selectedContactId);
  const currentMessages = selectedContactId ? messages[selectedContactId] || [] : [];

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [currentMessages, selectedContactId]);

  const createMessage = (content: Partial<Message>) => {
    return {
      id: Date.now().toString(),
      senderId: 'me',
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      isMe: true,
      status: 'sent' as const,
      ...content
    };
  };

  const updateMessagesAndSidebar = (newMessage: Message, previewText: string) => {
    if (!selectedContactId) return;

    setMessages(prev => ({
      ...prev,
      [selectedContactId]: [...(prev[selectedContactId] || []), newMessage]
    }));

    setContacts(prev => prev.map(c => 
      c.id === selectedContactId 
        ? { ...c, lastMessage: previewText, lastMessageTime: 'Just now' }
        : c
    ));
  };

  const handleSendMessage = () => {
    if (!inputText.trim() || !selectedContactId) return;
    const newMessage = createMessage({ text: inputText, type: 'text' as const });
    updateMessagesAndSidebar(newMessage as Message, inputText);
    setInputText('');
  };

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>, type: 'file' | 'image') => {
    const file = e.target.files?.[0];
    if (!file || !selectedContactId) return;

    const reader = new FileReader();
    reader.onload = (event) => {
      const fileUrl = event.target?.result as string;
      const newMessage = createMessage({
        type,
        fileUrl,
        fileName: file.name,
        text: type === 'image' ? 'Image' : file.name
      });
      updateMessagesAndSidebar(newMessage as Message, type === 'image' ? 'Sent an image' : 'Sent a file');
    };
    reader.readAsDataURL(file);
    
    // Reset input so same file can be selected again
    e.target.value = '';
  };

  const handleContactClick = (id: string) => {
    setSelectedContactId(id);
    setContacts(prev => prev.map(c => 
      c.id === id ? { ...c, unreadCount: 0 } : c
    ));
  };

  const filteredContacts = contacts.filter(c => 
    c.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
    c.role.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="flex h-[calc(100vh-140px)] bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-sm overflow-hidden transition-colors">
      
      {/* Hidden Inputs for Attachments */}
      <input 
        type="file" 
        ref={fileInputRef} 
        onChange={(e) => handleFileUpload(e, 'file')} 
        className="hidden" 
      />
      <input 
        type="file" 
        ref={imageInputRef} 
        onChange={(e) => handleFileUpload(e, 'image')} 
        accept="image/*" 
        className="hidden" 
      />

      {/* Sidebar List */}
      <div className={`
        w-full md:w-80 lg:w-96 border-r border-slate-200 dark:border-slate-800 flex flex-col
        ${selectedContactId ? 'hidden md:flex' : 'flex'}
      `}>
        {/* Header & Search */}
        <div className="p-4 border-b border-slate-200 dark:border-slate-800">
          <h2 className="text-xl font-bold text-slate-800 dark:text-white mb-4">Messages</h2>
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" size={16} />
            <input 
              type="text" 
              placeholder="Search conversations..." 
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-10 pr-4 py-2 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-500 text-sm text-slate-800 dark:text-white"
            />
          </div>
        </div>

        {/* Contact List */}
        <div className="flex-1 overflow-y-auto">
          {filteredContacts.map(contact => (
            <div 
              key={contact.id}
              onClick={() => handleContactClick(contact.id)}
              className={`
                p-4 flex items-start gap-3 cursor-pointer transition-colors border-b border-slate-50 dark:border-slate-800/50 hover:bg-slate-50 dark:hover:bg-slate-800/50
                ${selectedContactId === contact.id ? 'bg-blue-50 dark:bg-blue-900/10' : ''}
              `}
            >
              <div className="relative">
                <img src={contact.avatar} alt="" className="w-12 h-12 rounded-full object-cover" />
                <span className={`
                  absolute bottom-0 right-0 w-3 h-3 rounded-full border-2 border-white dark:border-slate-900
                  ${contact.status === 'online' ? 'bg-green-500' : contact.status === 'busy' ? 'bg-red-500' : 'bg-slate-400'}
                `} />
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex justify-between items-baseline mb-1">
                  <h3 className={`font-semibold text-sm truncate ${selectedContactId === contact.id ? 'text-blue-700 dark:text-blue-400' : 'text-slate-800 dark:text-white'}`}>
                    {contact.name}
                  </h3>
                  <span className="text-xs text-slate-400">{contact.lastMessageTime}</span>
                </div>
                <div className="flex justify-between items-center">
                  <p className="text-sm text-slate-500 dark:text-slate-400 truncate pr-2">
                    {contact.id === 'me' && 'You: '}{contact.lastMessage}
                  </p>
                  {contact.unreadCount > 0 && (
                    <span className="bg-blue-600 text-white text-xs font-bold w-5 h-5 flex items-center justify-center rounded-full shrink-0">
                      {contact.unreadCount}
                    </span>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Chat Area */}
      <div className={`
        flex-1 flex flex-col
        ${!selectedContactId ? 'hidden md:flex' : 'flex'}
      `}>
        {selectedContactId && activeContact ? (
          <>
            {/* Chat Header */}
            <div className="h-16 px-6 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between bg-white dark:bg-slate-900 shrink-0">
              <div className="flex items-center gap-3">
                <button 
                  onClick={() => setSelectedContactId(null)}
                  className="md:hidden p-2 -ml-2 text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-800 rounded-full"
                >
                  <ArrowLeft size={20} />
                </button>
                <img src={activeContact.avatar} alt="" className="w-10 h-10 rounded-full object-cover" />
                <div>
                  <h3 className="font-bold text-slate-800 dark:text-white text-sm">{activeContact.name}</h3>
                  <div className="flex items-center gap-1.5">
                    <span className={`w-2 h-2 rounded-full ${activeContact.status === 'online' ? 'bg-green-500' : activeContact.status === 'busy' ? 'bg-red-500' : 'bg-slate-400'}`} />
                    <span className="text-xs text-slate-500 dark:text-slate-400 capitalize">{activeContact.status}</span>
                  </div>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <button className="p-2 text-slate-400 hover:text-blue-600 dark:hover:text-blue-400 hover:bg-slate-50 dark:hover:bg-slate-800 rounded-full transition-colors">
                  <Phone size={20} />
                </button>
                <button className="p-2 text-slate-400 hover:text-blue-600 dark:hover:text-blue-400 hover:bg-slate-50 dark:hover:bg-slate-800 rounded-full transition-colors">
                  <Video size={20} />
                </button>
                <button className="p-2 text-slate-400 hover:text-blue-600 dark:hover:text-blue-400 hover:bg-slate-50 dark:hover:bg-slate-800 rounded-full transition-colors">
                  <MoreVertical size={20} />
                </button>
              </div>
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-6 bg-slate-50 dark:bg-slate-950">
              <div className="space-y-6">
                <div className="flex justify-center">
                  <span className="text-xs font-medium text-slate-400 bg-slate-200 dark:bg-slate-800 px-3 py-1 rounded-full">
                    Today
                  </span>
                </div>

                {currentMessages.map((msg, idx) => (
                  <div key={msg.id} className={`flex ${msg.isMe ? 'justify-end' : 'justify-start'}`}>
                    <div className={`flex flex-col max-w-[70%] ${msg.isMe ? 'items-end' : 'items-start'}`}>
                      <div 
                        className={`
                          rounded-2xl shadow-sm overflow-hidden
                          ${msg.isMe 
                            ? 'bg-blue-600 text-white rounded-tr-none' 
                            : 'bg-white dark:bg-slate-800 text-slate-800 dark:text-slate-200 border border-slate-200 dark:border-slate-700 rounded-tl-none'}
                        `}
                      >
                        {msg.type === 'image' && msg.fileUrl && (
                          <div className="p-1">
                            <img src={msg.fileUrl} alt="attachment" className="rounded-xl max-w-full h-auto max-h-64 object-cover" />
                          </div>
                        )}
                        
                        {msg.type === 'file' && (
                          <div className={`flex items-center gap-3 p-3 ${msg.isMe ? 'text-blue-50' : 'text-slate-600 dark:text-slate-300'}`}>
                            <div className={`p-2 rounded-lg ${msg.isMe ? 'bg-white/20' : 'bg-slate-100 dark:bg-slate-700'}`}>
                              <FileText size={20} />
                            </div>
                            <div className="flex-1 min-w-0">
                              <p className="text-sm font-medium truncate">{msg.fileName}</p>
                              <p className="text-xs opacity-80">2.4 MB</p>
                            </div>
                            <button className={`p-1.5 rounded-full ${msg.isMe ? 'hover:bg-white/20' : 'hover:bg-slate-100 dark:hover:bg-slate-700'}`}>
                              <Download size={16} />
                            </button>
                          </div>
                        )}

                        {msg.type === 'text' && (
                          <div className="px-4 py-3 text-sm">
                            {msg.text}
                          </div>
                        )}
                      </div>
                      
                      <div className="flex items-center gap-1 mt-1 px-1">
                        <span className="text-[10px] text-slate-400">{msg.timestamp}</span>
                        {msg.isMe && (
                          <CheckCheck size={12} className="text-blue-600 dark:text-blue-400" />
                        )}
                      </div>
                    </div>
                  </div>
                ))}
                <div ref={messagesEndRef} />
              </div>
            </div>

            {/* Input Area */}
            <div className="p-4 bg-white dark:bg-slate-900 border-t border-slate-200 dark:border-slate-800">
              <div className="flex items-center gap-2">
                <button 
                  onClick={() => fileInputRef.current?.click()}
                  className="p-2 text-slate-400 hover:text-blue-600 dark:hover:text-blue-400 hover:bg-slate-50 dark:hover:bg-slate-800 rounded-full transition-colors"
                  title="Attach File"
                >
                  <Paperclip size={20} />
                </button>
                <button 
                  onClick={() => imageInputRef.current?.click()}
                  className="hidden sm:block p-2 text-slate-400 hover:text-blue-600 dark:hover:text-blue-400 hover:bg-slate-50 dark:hover:bg-slate-800 rounded-full transition-colors"
                  title="Upload Image"
                >
                  <ImageIcon size={20} />
                </button>
                <div className="flex-1 relative">
                  <input 
                    type="text" 
                    value={inputText}
                    onChange={(e) => setInputText(e.target.value)}
                    onKeyDown={(e) => e.key === 'Enter' && handleSendMessage()}
                    placeholder="Type your message..."
                    className="w-full pl-4 pr-10 py-3 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:outline-none focus:border-blue-500 text-sm text-slate-800 dark:text-white placeholder:text-slate-400"
                  />
                  <button className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600">
                    <Smile size={20} />
                  </button>
                </div>
                <button 
                  onClick={handleSendMessage}
                  disabled={!inputText.trim()}
                  className="p-3 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed text-white rounded-xl transition-all shadow-lg shadow-blue-200 dark:shadow-none"
                >
                  <Send size={20} />
                </button>
              </div>
            </div>
          </>
        ) : (
          <div className="flex-1 flex flex-col items-center justify-center bg-slate-50 dark:bg-slate-950 text-center p-8">
            <div className="w-20 h-20 bg-blue-100 dark:bg-blue-900/30 rounded-full flex items-center justify-center mb-6 animate-pulse">
              <div className="w-12 h-12 bg-blue-600 rounded-full flex items-center justify-center">
                <Send size={24} className="text-white" />
              </div>
            </div>
            <h3 className="text-xl font-bold text-slate-800 dark:text-white mb-2">Select a Conversation</h3>
            <p className="text-slate-500 dark:text-slate-400 max-w-sm">
              Choose a contact from the list on the left to view messages or start a new conversation.
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default Messages;
