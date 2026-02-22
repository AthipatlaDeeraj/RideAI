import { useState } from 'react';
import { Card } from '../../components/common/Card';
import { Button } from '../../components/common/Button';
import { CheckCircle, X, Navigation, Clock } from 'lucide-react';

export const DriverHome = () => {
  const [isOnline, setIsOnline] = useState(true);

  return (
    <div className="max-w-2xl mx-auto space-y-6 p-6">
      <Card className="p-4">
        <div className="flex justify-between items-center">
          <div>
            <h2 className="text-xl font-semibold">Driver Dashboard</h2>
            <p className="text-gray-600">Manual Ride Acceptance Required</p>
          </div>
          <div className="flex items-center space-x-2">
            <span className="text-sm font-medium text-green-600">
              {isOnline ? 'Online' : 'Offline'}
            </span>
            <button
              onClick={() => setIsOnline(!isOnline)}
              className="w-12 h-6 rounded-full bg-green-500 flex items-center"
            >
              <div className="w-4 h-4 bg-white rounded-full translate-x-7" />
            </button>
          </div>
        </div>
      </Card>
      
      <Card className="p-8 text-center">
        <Navigation size={48} className="mx-auto mb-4 text-gray-400" />
        <p className="text-gray-600">Drivers must manually accept rides</p>
        <p className="text-sm text-gray-500 mt-1">No automatic assignment!</p>
      </Card>
    </div>
  );
};