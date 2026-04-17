import { CheckCircle2, XCircle } from 'lucide-react';

interface KnownBiologyCheck {
  gene: string;
  expected: 'up' | 'down';
  found: boolean;
}

interface Citation {
  title: string;
  url: string;
}

interface KnownBiologyTabProps {
  title: string;
  description: string;
  checks: KnownBiologyCheck[];
  citations: Citation[];
}

export function KnownBiologyTab({ title, description, checks, citations }: KnownBiologyTabProps) {
  return (
    <div className="max-w-4xl space-y-6">
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <h3 className="text-base font-medium mb-3">{title}</h3>
        <p className="text-sm text-gray-700 leading-relaxed mb-6">
          {description}
        </p>

        <div className="space-y-3">
          <h4 className="text-sm font-medium text-gray-900">Expected Gene Behavior</h4>
          <div className="grid grid-cols-2 gap-3">
            {checks.map((check) => (
              <div
                key={check.gene}
                className={`flex items-center gap-3 p-3 rounded-lg border ${
                  check.found
                    ? 'bg-green-50 border-green-200'
                    : 'bg-red-50 border-red-200'
                }`}
              >
                {check.found ? (
                  <CheckCircle2 className="w-5 h-5 text-green-600 flex-shrink-0" />
                ) : (
                  <XCircle className="w-5 h-5 text-red-600 flex-shrink-0" />
                )}
                <div className="flex-1">
                  <div className="font-medium text-sm">{check.gene}</div>
                  <div className="text-xs text-gray-600">
                    Expected: {check.expected === 'up' ? 'upregulated' : 'downregulated'}
                  </div>
                </div>
                {check.found && (
                  <span className="text-xs font-medium text-green-700">Found</span>
                )}
                {!check.found && (
                  <span className="text-xs font-medium text-red-700">Not found</span>
                )}
              </div>
            ))}
          </div>
        </div>

        {citations.length > 0 && (
          <div className="mt-6 pt-6 border-t border-gray-200">
            <h4 className="text-sm font-medium text-gray-900 mb-3">Citations</h4>
            <div className="space-y-2">
              {citations.map((citation, idx) => (
                <div key={idx} className="text-sm">
                  <a
                    href={citation.url}
                    className="text-blue-600 hover:text-blue-700 hover:underline"
                  >
                    {citation.title}
                  </a>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <div className="flex gap-3">
          <div className="flex-shrink-0 mt-0.5">
            <svg className="w-5 h-5 text-blue-600" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
            </svg>
          </div>
          <div className="flex-1">
            <h4 className="text-sm font-medium text-blue-900 mb-1">
              Why this matters
            </h4>
            <p className="text-sm text-blue-800 leading-relaxed">
              This validation against known biology builds confidence in the quality of the dataset. 
              When key marker genes behave as expected, it suggests the experiment worked correctly 
              and the data is reliable for discovering new biology.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
