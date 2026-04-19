'use client';
import React, { useEffect, useState } from 'react';
import styles from './HistorySidebar.module.css';

interface Session {
  id: string;
  title: string;
}

interface Props {
  currentId: string | null;
  onSelect: (id: string) => void;
  onNewChat: () => void;
  onDelete: (id: string) => void;
}

const HistorySidebar: React.FC<Props> = ({ currentId, onSelect, onNewChat, onDelete }) => {
  const [sessions, setSessions] = useState<Session[]>([]);


  useEffect(() => {
    let isMounted = true;
    const load = async () => {
      try {
        const res = await fetch('http://localhost:8000/history');
        const data = await res.json();
        if (isMounted) setSessions(data);
      } catch (e) {
        console.error("Error fetching history:", e);
      }
    };
    
    load();
    const interval = setInterval(load, 5000);
    return () => {
      isMounted = false;
      clearInterval(interval);
    };
  }, []);

  return (
    <aside className={styles.sidebar}>
      <button onClick={onNewChat} className={styles.newChatBtn}>
        <span>+</span> Nuevo Chat
      </button>

      <div className={styles.list}>
        {sessions.map((s) => (
          <div 
            key={s.id} 
            className={`${styles.item} ${currentId === s.id ? styles.active : ''}`}
            onClick={() => onSelect(s.id)}
          >
            <div className={styles.itemTitle}>{s.title}</div>
            <button 
              className={styles.deleteBtn}
              onClick={(e) => {
                e.stopPropagation();
                setSessions(prev => prev.filter(sess => sess.id !== s.id));
                onDelete(s.id);
              }}
            >
              ×
            </button>
          </div>
        ))}
      </div>

      <div className={styles.footer}>
        Jarvis AI v2.0
      </div>
    </aside>
  );
};

export default HistorySidebar;
