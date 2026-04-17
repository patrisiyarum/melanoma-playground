import { Atom, Share2, ChevronDown } from 'lucide-react';
import { examples, type Example } from '../data/mockData';
import { useState, useRef, useEffect } from 'react';

interface HeaderProps {
  onExampleSelect: (example: Example) => void;
  onAboutClick: () => void;
  onShareClick: () => void;
}

export function Header({ onExampleSelect, onAboutClick, onShareClick }: HeaderProps) {
  const [examplesOpen, setExamplesOpen] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setExamplesOpen(false);
      }
    }

    if (examplesOpen) {
      document.addEventListener('mousedown', handleClickOutside);
    }

    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, [examplesOpen]);

  return (
    <header className="h-[60px] border-b border-gray-200 bg-white px-6 flex items-center justify-between">
      <div className="flex items-center gap-2">
        <Atom className="w-5 h-5 text-blue-600" />
        <h1 className="text-lg font-medium">Perturbation Explorer</h1>
      </div>

      <div className="flex items-center gap-4">
        <div className="relative" ref={dropdownRef}>
          <button
            onClick={() => setExamplesOpen(!examplesOpen)}
            className="flex items-center gap-1 px-3 py-1.5 text-sm hover:bg-gray-50 rounded-md transition-colors"
          >
            Examples
            <ChevronDown className="w-4 h-4" />
          </button>

          {examplesOpen && (
            <div className="absolute right-0 mt-1 w-72 bg-white border border-gray-200 rounded-lg shadow-lg overflow-hidden z-50">
              {examples.map(example => (
                <button
                  key={example.id}
                  onClick={() => {
                    onExampleSelect(example);
                    setExamplesOpen(false);
                  }}
                  className="w-full px-4 py-2.5 text-sm text-left hover:bg-gray-50 transition-colors border-b border-gray-100 last:border-b-0"
                >
                  {example.name}
                </button>
              ))}
            </div>
          )}
        </div>

        <button
          onClick={onAboutClick}
          className="text-sm text-gray-600 hover:text-gray-900 transition-colors"
        >
          About
        </button>

        <button
          onClick={onShareClick}
          className="flex items-center gap-2 px-3 py-1.5 text-sm bg-blue-600 text-white rounded-md hover:bg-blue-700 transition-colors"
        >
          <Share2 className="w-4 h-4" />
          Share
        </button>
      </div>
    </header>
  );
}