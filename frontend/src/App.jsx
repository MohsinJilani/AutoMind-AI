import { useEffect, useMemo, useRef, useState } from 'react';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

function LoadingDots() {
  return (
    <div className="loading-dots" aria-label="Loading response">
      <span />
      <span />
      <span />
    </div>
  );
}

function CarCard({ car }) {
  return (
    <article className="car-card">
      <div className="car-card__glow" />
      <div className="car-card__header">
        <h4>{car.title}</h4>
        {car.score !== undefined && <span className="score-pill">Score {Number(car.score).toFixed(1)}</span>}
      </div>
      <div className="car-card__meta">
        <span>PKR {Number(car.price || 0).toLocaleString()}</span>
        <span>{car.city || 'N/A'}</span>
        <span>{car.year || 'N/A'}</span>
        <span>{car.mileage != null ? `${Number(car.mileage).toLocaleString()} km` : 'Mileage N/A'}</span>
      </div>
      <div className="car-card__info">
        <p><strong>Seller:</strong> {car.seller || 'PakWheels Listing'}</p>
        <p><strong>Contact:</strong> {car.phone || 'Hidden'}</p>
      </div>
      {car.reason && <p className="car-card__reason">{car.reason}</p>}
      <div className="car-card__actions">
        {car.whatsapp ? (
          <a href={car.whatsapp} target="_blank" rel="noreferrer" className="button button--ghost">
            WhatsApp
          </a>
        ) : null}
        {car.url ? (
          <a href={car.url} target="_blank" rel="noreferrer" className="button button--ghost">
            Open PakWheels
          </a>
        ) : null}
      </div>
    </article>
  );
}

function MessageBubble({ message, onSpeak }) {
  const isUser = message.role === 'user';
  const [isSpeaking, setIsSpeaking] = useState(false);

  const handleSpeak = () => {
    if (!window.speechSynthesis) return;
    
    if (isSpeaking) {
      window.speechSynthesis.cancel();
      setIsSpeaking(false);
    } else {
      const utterance = new SpeechSynthesisUtterance(message.text);
      utterance.rate = 1;
      utterance.pitch = 1;
      utterance.onend = () => setIsSpeaking(false);
      window.speechSynthesis.cancel();
      window.speechSynthesis.speak(utterance);
      setIsSpeaking(true);
    }
  };

  return (
    <div className={`message-row ${isUser ? 'message-row--user' : 'message-row--assistant'}`}>
      <div className={`message-bubble ${isUser ? 'message-bubble--user' : 'message-bubble--assistant'}`}>
        <div className="message-bubble__top">
          <span className="message-bubble__role">{isUser ? 'You' : 'AutoMind'}</span>
          {!isUser && message.meta ? <span className="message-bubble__meta">{message.meta}</span> : null}
          {!isUser && (
            <button 
              className="speak-button" 
              onClick={handleSpeak}
              title={isSpeaking ? 'Stop speaking' : 'Speak response'}
            >
              {isSpeaking ? '🔊 Stop' : '🔉 Speak'}
            </button>
          )}
        </div>
        <p>{message.text}</p>
        {!isUser && message.cars?.length ? (
          <div className="car-grid">
            {message.cars.map((car, index) => (
              <CarCard key={`${car.title}-${index}`} car={car} />
            ))}
          </div>
        ) : null}
        {!isUser && message.cars?.length ? (
          <div className="card-hint">Open the listing or WhatsApp the seller directly from each card.</div>
        ) : null}
      </div>
    </div>
  );
}

export default function App() {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      text: 'Ask about car recommendations or customer support queries. Try “Need a Honda under 30 lakh” or “What is your refund policy?”',
      meta: 'Ready',
      cars: [],
    },
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [voiceEnabled, setVoiceEnabled] = useState(true);
  const messagesEndRef = useRef(null);
  const recognitionRef = useRef(null);

  const supportsSpeechRecognition = useMemo(
    () => Boolean(typeof window !== 'undefined' && (window.SpeechRecognition || window.webkitSpeechRecognition)),
    [],
  );

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  // Initialize speech recognition only once
  useEffect(() => {
    if (!supportsSpeechRecognition) {
      return;
    }

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    const recognition = new SpeechRecognition();
    recognition.language = 'en-US';
    recognition.interimResults = false;
    recognition.continuous = false;

    let finalTranscript = '';

    recognition.onstart = () => {
      finalTranscript = '';
      setIsListening(true);
    };

    recognition.onresult = (event) => {
      for (let i = event.resultIndex; i < event.results.length; i++) {
        const transcript = event.results[i][0].transcript;
        if (event.results[i].isFinal) {
          finalTranscript = transcript;
        }
      }
    };

    recognition.onend = () => {
      setIsListening(false);
      // Auto-send transcript if we got a final result
      if (finalTranscript.trim()) {
        // Stop previous speech
        window.speechSynthesis?.cancel();
        // Set input and trigger send
        setInput(finalTranscript);
        setMessages((current) => [...current, { role: 'user', text: finalTranscript }]);
        setIsLoading(true);
        
        // Fetch response
        fetch(`${API_BASE}/ask`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ message: finalTranscript }),
        })
          .then((res) => res.json())
          .then((payload) => {
            const ai = payload.ai_response || {};
            const meta = [
              payload.type,
              ai.intent?.brand ? `brand: ${ai.intent.brand}` : null,
              ai.confidence != null ? `confidence: ${Number(ai.confidence).toFixed(2)}` : null,
            ]
              .filter(Boolean)
              .join(' • ');

            setMessages((current) => [
              ...current,
              {
                role: 'assistant',
                text: ai.answer || 'No response returned.',
                meta,
                cars: (payload.cars || []).map((car) => ({
                  ...car,
                  phone: car.phone || car.contact || 'Hidden',
                })),
              },
            ]);
          })
          .catch((error) => {
            setMessages((current) => [
              ...current,
              {
                role: 'assistant',
                text: 'The backend is unavailable right now. Please retry after starting the FastAPI server.',
                meta: 'Error',
                cars: [],
              },
            ]);
          })
          .finally(() => {
            setIsLoading(false);
            setInput('');
          });
      }
    };

    recognition.onerror = (event) => {
      setIsListening(false);
      console.error('Speech recognition error:', event.error);
    };

    recognitionRef.current = recognition;
  }, [supportsSpeechRecognition]);

  const speak = (text) => {
    if (!voiceEnabled || typeof window === 'undefined' || !window.speechSynthesis) return;
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 1;
    utterance.pitch = 1;
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(utterance);
  };

  const sendMessage = async () => {
    const query = input.trim();
    if (!query || isLoading) return;

    setMessages((current) => [...current, { role: 'user', text: query }]);
    setInput('');
    setIsLoading(true);

    try {
      const response = await fetch(`${API_BASE}/ask`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: query }),
      });
      const payload = await response.json();
      const ai = payload.ai_response || {};
      const meta = [payload.type, ai.intent?.brand ? `brand: ${ai.intent.brand}` : null, ai.confidence != null ? `confidence: ${Number(ai.confidence).toFixed(2)}` : null]
        .filter(Boolean)
        .join(' • ');

      setMessages((current) => [
        ...current,
        {
          role: 'assistant',
          text: ai.answer || 'No response returned.',
          meta,
          cars: (payload.cars || []).map((car) => ({
            ...car,
            phone: car.phone || car.contact || 'Hidden',
          })),
        },
      ]);
    } catch (error) {
      setMessages((current) => [
        ...current,
        {
          role: 'assistant',
          text: 'The backend is unavailable right now. Please retry after starting the FastAPI server.',
          meta: 'Error',
          cars: [],
        },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (event) => {
    if (event.key === 'Enter') {
      event.preventDefault();
      sendMessage();
    }
  };

  const startListening = () => {
    if (!supportsSpeechRecognition || !recognitionRef.current) {
      const fallback = window.prompt('Speech recognition is unavailable here. Type your query instead.');
      if (fallback) {
        setInput(fallback);
      }
      return;
    }

    try {
      if (isListening) {
        recognitionRef.current.stop();
        setIsListening(false);
        return;
      }

      setIsListening(true);
      recognitionRef.current.start();
    } catch (error) {
      setIsListening(false);
      const fallback = window.prompt('Voice input could not start. Type your query instead.');
      if (fallback) {
        setInput(fallback);
      }
    }
  };

  return (
    <div className="shell">
      <aside className="hero-panel">
        <div className="brand-mark">AM</div>
        <h1>AutoMind AI</h1>
        <p className="hero-panel__description">
          University-grade assistant for car recommendations, FAQ handling, escalation, and interaction logging.
        </p>
        <div className="hero-panel__stats">
          <div>
            <strong>/ask</strong>
            <span>Main AI endpoint</span>
          </div>
          <div>
            <strong>/chat</strong>
            <span>Alias endpoint</span>
          </div>
          <div>
            <strong>/escalate</strong>
            <span>Human fallback</span>
          </div>
        </div>
      </aside>

      <main className="chat-panel">
        <header className="chat-panel__header">
          <div>
            <p className="eyebrow">FastAPI + React + SQLite</p>
            <h2>Customer support and car recommendations in one place</h2>
          </div>
          <button className={`toggle ${voiceEnabled ? 'toggle--on' : ''}`} onClick={() => setVoiceEnabled((value) => !value)}>
            Voice output {voiceEnabled ? 'on' : 'off'}
          </button>
        </header>

        <section className="messages">
          {messages.map((message, index) => (
            <MessageBubble key={`${message.role}-${index}`} message={message} />
          ))}
          {isLoading ? (
            <div className="message-row message-row--assistant">
              <div className="message-bubble message-bubble--assistant">
                <LoadingDots />
              </div>
            </div>
          ) : null}
          <div ref={messagesEndRef} />
        </section>

        <footer className="composer">
          <button className={`voice-button ${isListening ? 'voice-button--active' : ''}`} onClick={startListening}>
            {isListening ? 'Listening…' : supportsSpeechRecognition ? 'Voice' : 'Voice unavailable'}
          </button>
          <textarea
            value={input}
            onChange={(event) => setInput(event.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask about a car, refund policy, delivery, card issues, and more"
            rows={2}
          />
          <button className="send-button" onClick={sendMessage} disabled={isLoading}>
            Send
          </button>
        </footer>
      </main>
    </div>
  );
}
