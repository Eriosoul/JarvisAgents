'use client';
import React, { useState, useEffect, useRef } from 'react';
import Orb from './Orb';
import styles from './VoiceAssistant.module.css';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

type AssistantState = 'idle' | 'listening' | 'thinking' | 'speaking';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  files?: string[];
}

interface Props {
  sessionId: string | null;
  onSessionCreated: (id: string) => void;
}

interface FileData {
  name: string;
  path: string;
}

// Interfaces para SpeechRecognition (Web Speech API)
interface ISpeechRecognitionEvent extends Event {
  results: {
    [key: number]: {
      [key: number]: {
        transcript: string;
      };
    };
  };
}

interface ISpeechRecognition extends EventTarget {
  continuous: boolean;
  interimResults: boolean;
  lang: string;
  onstart: () => void;
  onresult: (event: ISpeechRecognitionEvent) => void;
  onend: () => void;
  onerror: (event: { error: string }) => void;
  start: () => void;
  stop: () => void;
}

const VoiceAssistant: React.FC<Props> = ({ sessionId, onSessionCreated }) => {
  const [state, setState] = useState<AssistantState>('idle');
  const [isConversing, setIsConversing] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [textInput, setTextInput] = useState('');
  const [attachedFiles, setAttachedFiles] = useState<FileData[]>([]);
  const fileInputRef = useRef<HTMLInputElement>(null);
  
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const recognitionRef = useRef<ISpeechRecognition | null>(null);
  const isConversingRef = useRef(false);
  const stateRef = useRef<AssistantState>('idle');
  const messagesEndRef = useRef<HTMLDivElement | null>(null);

  const startListening = React.useCallback(() => {
    try {
      recognitionRef.current?.start();
    } catch (e: unknown) {
      const err = e as Error;
      if (err.name !== 'InvalidStateError') console.error(e);
    }
  }, []);

  const processWithAI = React.useCallback(async (text: string, filesToInclude?: FileData[]) => {
    setState('thinking');
    
    const filesToSend = filesToInclude || attachedFiles;
    const newUserMsg: Message = { 
        role: 'user', 
        content: text,
        files: filesToSend.map(f => f.name)
    };
    
    setMessages(prev => [...prev, newUserMsg, { role: 'assistant', content: '' }]);

    try {
      const response = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          message: text, 
          session_id: sessionId,
          file_paths: filesToSend.map(f => f.path)
        })
      });

      if (!response.body) throw new Error('No response body');
      
      const newSessionId = response.headers.get('X-Session-Id');
      if (!sessionId && newSessionId) onSessionCreated(newSessionId);

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let fullContent = '';

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        
        const chunk = decoder.decode(value, { stream: true });
        fullContent += chunk;
        
        // Actualizar el último mensaje (el del asistente que estaba vacío)
        setMessages(prev => {
          const updated = [...prev];
          const last = updated[updated.length - 1];
          if (last.role === 'assistant') {
            last.content = fullContent;
          }
          return updated;
        });
      }

      setAttachedFiles([]);
      if (isConversingRef.current) {
        setState('speaking');
        const voiceUrl = `http://localhost:8000/voice?text=${encodeURIComponent(fullContent)}`;
        if (audioRef.current) {
          audioRef.current.src = voiceUrl;
          audioRef.current.play();
        }
        setTimeout(() => { try { recognitionRef.current?.start(); } catch { /* ignore */ } }, 100);
      } else {
        setState('idle');
      }
    } catch (error) {
      console.error('Error:', error);
      setState('idle');
    }
  }, [sessionId, attachedFiles, onSessionCreated]);

  const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setState('thinking');
    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await fetch('http://localhost:8000/upload', {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      setAttachedFiles(prev => [...prev, { name: data.filename, path: data.server_path }]);
      setState('idle');
    } catch (error) {
      console.error("Error uploading:", error);
      setState('idle');
    }
  };

  const handleSendText = (e: React.FormEvent) => {
    e.preventDefault();
    if (!textInput.trim() && attachedFiles.length === 0) return;
    processWithAI(textInput || "Analiza los archivos adjuntos");
    setTextInput('');
  };

  // Sincronizar refs
  useEffect(() => { isConversingRef.current = isConversing; }, [isConversing]);
  useEffect(() => { stateRef.current = state; }, [state]);

  // Cargar historial
  useEffect(() => {
    let isMounted = true;
    if (sessionId) {
      const loadHistory = async () => {
        try {
          const res = await fetch(`http://localhost:8000/history/${sessionId}`);
          const data = await res.json();
          if (isMounted) {
            setMessages(data.map((m: { role: string, content: string }) => ({
              role: m.role === 'user' ? 'user' : 'assistant',
              content: m.content
            })));
          }
        } catch (e) {
          console.error("Error loading session:", e);
        }
      };
      loadHistory();
    } else {
      // Usar un microtask para evitar el error de linting sobre cascading renders
      queueMicrotask(() => {
        if (isMounted) setMessages([]);
      });
    }
    return () => { isMounted = false; };
  }, [sessionId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Inicializar Reconocimiento de Voz
  useEffect(() => {
    if (typeof window !== 'undefined') {
      const win = window as unknown as { SpeechRecognition?: unknown; webkitSpeechRecognition?: unknown };
      const SpeechRecognition = (win.SpeechRecognition || win.webkitSpeechRecognition) as { new(): ISpeechRecognition };
      if (SpeechRecognition) {
        recognitionRef.current = new SpeechRecognition() as ISpeechRecognition;
        if (recognitionRef.current) {
          recognitionRef.current.continuous = false;
          recognitionRef.current.interimResults = false;
          recognitionRef.current.lang = 'es-ES';

          recognitionRef.current.onstart = () => setState('listening');
          recognitionRef.current.onresult = (event: ISpeechRecognitionEvent) => {
            const text = event.results[0][0].transcript;
            if (stateRef.current === 'speaking' || stateRef.current === 'thinking') {
              audioRef.current?.pause();
            }
            processWithAI(text);
          };
          recognitionRef.current.onend = () => {
            if (stateRef.current === 'listening') setState('idle');
          };
          recognitionRef.current.onerror = (event: { error: string }) => {
            if (event.error === 'no-speech' && isConversingRef.current) {
              setTimeout(() => { try { recognitionRef.current?.start(); } catch { /* ignore */ } }, 300);
            } else {
              setState('idle');
            }
          };
        }
      }
    }
  }, [processWithAI]);

  return (
    <div className={styles.chatContainer}>
      <header className={styles.header}>
        <Orb state={state} />
        <div className={styles.headerInfo}>
          <h2>Jarvis AI</h2>
          <span>{state === 'listening' ? 'Escuchando...' : state === 'thinking' ? 'Pensando...' : state === 'speaking' ? 'Hablando...' : 'En línea'}</span>
        </div>
        <button 
          onClick={() => {
            setIsConversing(!isConversing);
            if (!isConversing) startListening();
          }} 
          className={`${styles.voiceToggle} ${isConversing ? styles.active : ''}`}
        >
          {isConversing ? '🔴 Detener Voz' : '🎙️ Modo Voz'}
        </button>
      </header>

      <div className={styles.messageList}>
        {messages.length === 0 && (
          <div className={styles.welcome}>
            <h1>¿En qué puedo ayudarte hoy?</h1>
          </div>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`${styles.messageWrapper} ${m.role === 'user' ? styles.userRow : styles.jarvisRow}`}>
            <div className={styles.bubble}>
              {m.files && m.files.length > 0 && (
                <div className={styles.messageFiles}>
                  {m.files.map((fname, fidx) => (
                    <div key={fidx} className={styles.msgFileBadge}>📎 {fname}</div>
                  ))}
                </div>
              )}
              <ReactMarkdown 
                remarkPlugins={[remarkGfm]}
                components={{
                  code({ inline, className, children, ...props }: { inline?: boolean; className?: string; children?: React.ReactNode }) {
                    const match = /language-(\w+)/.exec(className || '');
                    const codeString = String(children).replace(/\n$/, '');
                    
                    if (!inline && match) {
                      return (
                        <div className={styles.codeBlockContainer}>
                          <div className={styles.codeHeader}>
                            <span>{match[1]}</span>
                            <button 
                              onClick={() => {
                                navigator.clipboard.writeText(codeString);
                                alert("¡Código copiado!");
                              }}
                              className={styles.copyBtn}
                            >
                              Copiar
                            </button>
                          </div>
                          <pre className={className} {...props}>
                            <code>{children}</code>
                          </pre>
                        </div>
                      );
                    }
                    return <code className={className} {...props}>{children}</code>;
                  }
                }}
              >
                {m.content}
              </ReactMarkdown>
            </div>
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSendText} className={styles.inputArea}>
        {attachedFiles.length > 0 && (
          <div className={styles.attachmentBar}>
            {attachedFiles.map((file, idx) => (
              <div key={idx} className={styles.fileChip}>
                📎 {file.name}
                <button type="button" onClick={() => setAttachedFiles(prev => prev.filter((_, i) => i !== idx))}>×</button>
              </div>
            ))}
          </div>
        )}
        <div className={styles.inputWrapper}>
          <input 
            type="file" 
            ref={fileInputRef} 
            style={{ display: 'none' }} 
            onChange={handleFileSelect}
          />
          <button 
            type="button" 
            className={styles.attachBtn} 
            onClick={() => fileInputRef.current?.click()}
            disabled={state === 'thinking'}
          >
            <svg viewBox="0 0 24 24" width="24" height="24"><path fill="currentColor" d="M16.5 6v11.5c0 2.21-1.79 4-4 4s-4-1.79-4-4V5c0-1.38 1.12-2.5 2.5-2.5s2.5 1.12 2.5 2.5v10.5c0 .55-.45 1-1 1s-1-.45-1-1V6H10v9.5c0 1.93 1.57 3.5 3.5 3.5s3.5-1.57 3.5-3.5V5c0-2.48-2.02-4.5-4.5-4.5S8 2.52 8 5v12.5c0 3.59 2.91 6.5 6.5 6.5s6.5-2.91 6.5-6.5V6h-1.5z"/></svg>
          </button>
          <input 
            type="text" 
            value={textInput}
            onChange={(e) => setTextInput(e.target.value)}
            placeholder="Escribe un mensaje o adjunta un archivo..."
            disabled={state === 'thinking'}
          />
          <button type="submit" className={styles.sendBtn} disabled={(!textInput.trim() && attachedFiles.length === 0) || state === 'thinking'}>
            <svg viewBox="0 0 24 24" width="24" height="24"><path fill="currentColor" d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/></svg>
          </button>
        </div>
      </form>

      <audio ref={audioRef} onEnded={() => setState('idle')} style={{ display: 'none' }} />
    </div>
  );
};

export default VoiceAssistant;
