import { useState } from 'react';
import { Card } from '../../components/common/Card';
import { Button } from '../../components/common/Button';
import { Input } from '../../components/common/Input';
import { Modal } from '../../components/common/Modal';
import { 
  Wallet, 
  CreditCard, 
  QrCode,
  Plus,
  Send,
  TrendingUp,
  DollarSign,
  ArrowUpRight,
  ArrowDownLeft,
  CheckCircle,
  Calendar
} from 'lucide-react';
import { motion } from 'framer-motion';

export const Payments = () => {
  const [showAddMoney, setShowAddMoney] = useState(false);
  const [showQRScanner, setShowQRScanner] = useState(false);
  const [amount, setAmount] = useState('');

  const walletBalance = 2450.75;
  
  const transactions = [
    { id: 1, type: 'debit', title: 'Ride to Airport', amount: 125, date: '2 hours ago', status: 'completed' },
    { id: 2, type: 'credit', title: 'Wallet Recharge', amount: 500, date: '1 day ago', status: 'completed' },
    { id: 3, type: 'debit', title: 'Ride to Mall', amount: 85, date: '2 days ago', status: 'completed' },
    { id: 4, type: 'credit', title: 'Cashback', amount: 50, date: '3 days ago', status: 'completed' },
    { id: 5, type: 'debit', title: 'Ride to Office', amount: 95, date: '4 days ago', status: 'completed' },
  ];

  const savedCards = [
    { id: 1, type: 'visa', last4: '4532', expiry: '12/26' },
    { id: 2, type: 'mastercard', last4: '8976', expiry: '08/25' },
  ];

  const quickAmounts = [100, 250, 500, 1000];

  return (
    <div className="space-y-6">
      {/* Wallet Balance Card */}
      <Card className="p-6 bg-gradient-to-br from-blue-600 to-purple-600 text-white">
        <div className="flex items-center justify-between mb-6">
          <div>
            <p className="text-blue-100 text-sm mb-1">Total Balance</p>
            <h2 className="text-4xl font-bold">₹{walletBalance.toFixed(2)}</h2>
          </div>
          <Wallet size={48} className="text-blue-200" />
        </div>

        <div className="grid grid-cols-3 gap-4">
          <Button 
            onClick={() => setShowAddMoney(true)}
            className="bg-white text-blue-600 hover:bg-blue-50"
            size="sm"
          >
            <Plus size={18} />
            Add Money
          </Button>
          
          <Button 
            className="bg-white bg-opacity-20 hover:bg-opacity-30 backdrop-blur-sm"
            size="sm"
          >
            <Send size={18} />
            Send
          </Button>
          
          <Button 
            onClick={() => setShowQRScanner(true)}
            className="bg-white bg-opacity-20 hover:bg-opacity-30 backdrop-blur-sm"
            size="sm"
          >
            <QrCode size={18} />
            Scan QR
          </Button>
        </div>
      </Card>

      {/* Quick Stats */}
      <div className="grid grid-cols-2 gap-4">
        <Card className="p-4 bg-green-50">
          <div className="flex items-center gap-3 mb-2">
            <div className="p-2 bg-green-100 rounded-lg">
              <TrendingUp className="text-green-600" size={20} />
            </div>
            <span className="text-sm font-medium text-gray-600">This Month</span>
          </div>
          <p className="text-2xl font-bold text-gray-900">₹3,450</p>
          <p className="text-xs text-gray-500 mt-1">43 transactions</p>
        </Card>

        <Card className="p-4 bg-blue-50">
          <div className="flex items-center gap-3 mb-2">
            <div className="p-2 bg-blue-100 rounded-lg">
              <DollarSign className="text-blue-600" size={20} />
            </div>
            <span className="text-sm font-medium text-gray-600">Cashback</span>
          </div>
          <p className="text-2xl font-bold text-gray-900">₹180</p>
          <p className="text-xs text-gray-500 mt-1">Earned this month</p>
        </Card>
      </div>

      {/* Payment Methods */}
      <Card className="p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-bold text-gray-900 flex items-center gap-2">
            <CreditCard className="text-blue-600" size={24} />
            Payment Methods
          </h3>
          <Button variant="ghost" size="sm">Add New</Button>
        </div>

        <div className="space-y-3">
          {savedCards.map((card) => (
            <Card key={card.id} hoverable className="p-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <div className="w-12 h-8 bg-gradient-to-br from-blue-500 to-purple-500 rounded flex items-center justify-center text-white font-bold text-xs">
                    {card.type === 'visa' ? 'VISA' : 'MC'}
                  </div>
                  <div>
                    <p className="font-semibold text-gray-900">•••• {card.last4}</p>
                    <p className="text-sm text-gray-500">Expires {card.expiry}</p>
                  </div>
                </div>
                <CheckCircle className="text-green-600" size={20} />
              </div>
            </Card>
          ))}

          {/* Stripe/PayPal Buttons */}
          <div className="grid grid-cols-2 gap-4 mt-4">
            <Card hoverable className="p-4 text-center cursor-pointer border-2 border-blue-200 hover:border-blue-400">
              <div className="text-4xl mb-2">💳</div>
              <p className="font-semibold text-gray-900">Stripe</p>
              <p className="text-xs text-gray-500">Pay with Stripe</p>
            </Card>

            <Card hoverable className="p-4 text-center cursor-pointer border-2 border-blue-200 hover:border-blue-400">
              <div className="text-4xl mb-2">💙</div>
              <p className="font-semibold text-gray-900">PayPal</p>
              <p className="text-xs text-gray-500">Pay with PayPal</p>
            </Card>
          </div>
        </div>
      </Card>

      {/* Transaction History */}
      <Card className="p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-bold text-gray-900">Recent Transactions</h3>
          <Button variant="ghost" size="sm">View All</Button>
        </div>

        <div className="space-y-3">
          {transactions.map((txn) => (
            <motion.div
              key={txn.id}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: txn.id * 0.1 }}
            >
              <Card hoverable className="p-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <div className={`p-2 rounded-full ${
                      txn.type === 'credit' ? 'bg-green-100' : 'bg-red-100'
                    }`}>
                      {txn.type === 'credit' ? (
                        <ArrowDownLeft className="text-green-600" size={20} />
                      ) : (
                        <ArrowUpRight className="text-red-600" size={20} />
                      )}
                    </div>
                    <div>
                      <p className="font-semibold text-gray-900">{txn.title}</p>
                      <p className="text-sm text-gray-500">{txn.date}</p>
                    </div>
                  </div>
                  <div className="text-right">
                    <p className={`font-bold text-lg ${
                      txn.type === 'credit' ? 'text-green-600' : 'text-red-600'
                    }`}>
                      {txn.type === 'credit' ? '+' : '-'}₹{txn.amount}
                    </p>
                    <span className="text-xs text-gray-500 capitalize">{txn.status}</span>
                  </div>
                </div>
              </Card>
            </motion.div>
          ))}
        </div>
      </Card>

      {/* Add Money Modal */}
      <Modal
        isOpen={showAddMoney}
        onClose={() => setShowAddMoney(false)}
        title="Add Money to Wallet"
      >
        <div className="space-y-4">
          <Input
            type="number"
            label="Enter Amount"
            placeholder="₹ 0"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            icon={DollarSign}
          />

          <div>
            <p className="text-sm font-medium text-gray-600 mb-2">Quick Select</p>
            <div className="grid grid-cols-4 gap-2">
              {quickAmounts.map((amt) => (
                <button
                  key={amt}
                  onClick={() => setAmount(amt.toString())}
                  className="py-2 px-4 border-2 border-gray-300 rounded-lg hover:border-blue-500 hover:bg-blue-50 transition-colors font-semibold text-gray-700"
                >
                  ₹{amt}
                </button>
              ))}
            </div>
          </div>

          <Button className="w-full" size="lg">
            Add ₹{amount || '0'} to Wallet
          </Button>
        </div>
      </Modal>

      {/* QR Scanner Modal */}
      <Modal
        isOpen={showQRScanner}
        onClose={() => setShowQRScanner(false)}
        title="Scan QR Code"
      >
        <div className="space-y-4">
          <div className="w-full h-64 bg-gray-900 rounded-lg flex items-center justify-center">
            <div className="text-center text-white">
              <QrCode size={64} className="mx-auto mb-4" />
              <p>Camera View Placeholder</p>
              <p className="text-sm text-gray-400 mt-2">QR Scanner Integration</p>
            </div>
          </div>
          
          <div className="border-2 border-dashed border-gray-300 rounded-lg p-4 text-center">
            <p className="text-sm text-gray-600">Point camera at QR code to scan</p>
          </div>

          <Button variant="outline" className="w-full">
            Upload QR Image
          </Button>
        </div>
      </Modal>
    </div>
  );
};
