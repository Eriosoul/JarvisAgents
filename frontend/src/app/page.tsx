'use client';
import { useState } from 'react';
import VoiceAssistant from '../components/VoiceAssistant';
import HistorySidebar from '../components/HistorySidebar';

export default function Home() {
  const [currentSessionId, setCurrentSessionId] = useState<string | null>(null);

  const handleNewChat = () => {
    setCurrentSessionId(null); // Reset para crear uno nuevo al primer mensaje
  };

  const handleDeleteSession = async (id: string) => {
    try {
      await fetch(`http://localhost:8000/history/${id}`, { method: 'DELETE' });
      if (currentSessionId === id) setCurrentSessionId(null);
    } catch (e) {
      console.error("Error deleting session:", e);
    }
  };

  return (
    <main style={{ display: 'flex', height: '100vh', width: '100vw', overflow: 'hidden' }}>
      <HistorySidebar 
        currentId={currentSessionId}
        onSelect={setCurrentSessionId}
        onNewChat={handleNewChat}
        onDelete={handleDeleteSession}
      />
      
      <div style={{ flex: 1, position: 'relative' }}>
        <VoiceAssistant 
          sessionId={currentSessionId}
          onSessionCreated={setCurrentSessionId}
        />
      </div>
    </main>
  );
}
