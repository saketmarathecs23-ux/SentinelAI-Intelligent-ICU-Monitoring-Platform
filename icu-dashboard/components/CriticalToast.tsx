import React, { useEffect, useState } from 'react';

interface CriticalToastProps {
  show: boolean;
  onDismiss: () => void;
}

const CriticalToast: React.FC<CriticalToastProps> = ({ show, onDismiss }) => {
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    if (show) {
      // Trigger slide-in animation
      setVisible(true);

      // Auto-dismiss after 5 seconds
      const timer = setTimeout(() => {
        setVisible(false);
        setTimeout(onDismiss, 300); // Wait for slide-out animation
      }, 5000);

      return () => clearTimeout(timer);
    }
  }, [show, onDismiss]);

  if (!show && !visible) return null;

  return (
    <div
      className={`
        fixed top-4 right-4 z-50
        bg-red-950/80 backdrop-blur-md
        border border-red-500/50
        text-white px-6 py-4 rounded-xl
        shadow-lg shadow-red-900/30
        transform transition-all duration-300 ease-in-out
        ${visible ? 'translate-x-0 opacity-100' : 'translate-x-full opacity-0'}
      `}
      role="alert"
    >
      <div className="flex items-start gap-3">
        <div className="w-3 h-3 rounded-full bg-red-500 animate-pulse mt-1.5" />
        <div>
          <h3 className="font-semibold text-base text-red-100">CRITICAL ALERT</h3>
          <p className="text-red-300/80 text-sm mt-1">
            Immediate clinical attention required.
          </p>
        </div>
        <button
          onClick={() => {
            setVisible(false);
            setTimeout(onDismiss, 300);
          }}
          className="ml-4 text-red-400/60 hover:text-red-200 text-xl leading-none transition-colors"
          aria-label="Dismiss"
        >
          ×
        </button>
      </div>
    </div>
  );
};

export default CriticalToast;
