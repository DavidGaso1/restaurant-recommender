import { useState, useEffect } from 'react';
import { useAuthStore } from '@/store';
import { usePaymentStore } from '@/stores/payment';
import { CreditCard, Clock, CheckCircle, ArrowLeft, Copy } from 'lucide-react';
import { Link } from 'react-router-dom';

const FundAccount = () => {
  const { user, token } = useAuthStore();
  const { balance, transactions, fetchBalance, fundAccount, getTransactions, isLoading } = usePaymentStore();
  const [amount, setAmount] = useState('');
  const [fundingDetails, setFundingDetails] = useState(null);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (token) {
      fetchBalance(token);
      getTransactions(token);
    }
  }, [token]);

  const handleFundAccount = async (e) => {
    e.preventDefault();
    if (!amount || parseFloat(amount) < 100) {
      alert('Minimum funding amount is ₦100');
      return;
    }

    try {
      const result = await fundAccount(parseFloat(amount), token);
      setFundingDetails(result);
      setAmount('');
      // Refresh transactions
      await getTransactions(token);
    } catch (error) {
      alert(`Failed to initiate funding: ${error.message}`);
    }
  };

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const formatCurrency = (amount) => `₦${amount?.toLocaleString('en-NG', { minimumFractionDigits: 2 })}`;

  const getStatusBadge = (status) => {
    const badges = {
      pending: 'bg-yellow-100 text-yellow-700',
      completed: 'bg-green-100 text-green-700',
      failed: 'bg-red-100 text-red-700'
    };
    return badges[status] || 'bg-gray-100 text-gray-700';
  };

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      {/* Header */}
      <div className="mb-8">
        <Link to="/dashboard" className="inline-flex items-center text-primary-600 hover:text-primary-700 mb-4">
          <ArrowLeft size={20} className="mr-2" />
          Back to Dashboard
        </Link>
        <h1 className="text-3xl font-bold text-secondary-900">Fund Your Account</h1>
        <p className="text-secondary-600 mt-2">Add funds to your NutriDine wallet</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Main Funding Section */}
        <div className="lg:col-span-2 space-y-6">
          {/* Current Balance */}
          <div className="bg-gradient-to-br from-primary-600 to-primary-800 rounded-2xl p-8 text-white shadow-lg">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-primary-100 text-sm font-medium mb-1">Available Balance</p>
                <h2 className="text-4xl font-bold">{formatCurrency(balance)}</h2>
              </div>
              <div className="p-4 bg-white/20 rounded-xl">
                <CreditCard size={32} />
              </div>
            </div>
          </div>

          {/* Funding Form */}
          {!fundingDetails ? (
            <div className="bg-white rounded-2xl border border-secondary-100 p-6 shadow-sm">
              <h3 className="text-xl font-bold text-secondary-900 mb-6">Add Funds</h3>
              <form onSubmit={handleFundAccount}>
                <div className="mb-6">
                  <label className="block text-sm font-medium text-secondary-700 mb-2">
                    Amount (₦)
                  </label>
                  <input
                    type="number"
                    min="100"
                    step="0.01"
                    value={amount}
                    onChange={(e) => setAmount(e.target.value)}
                    className="w-full px-4 py-3 rounded-lg border border-secondary-200 focus:border-primary-500 focus:ring-2 focus:ring-primary-200 text-lg"
                    placeholder="Enter amount (minimum ₦100)"
                    required
                  />
                  <p className="text-xs text-secondary-500 mt-2">Minimum: ₦100 • Maximum: ₦1,000,000</p>
                </div>

                <button
                  type="submit"
                  disabled={isLoading}
                  className="btn btn-primary w-full text-lg py-3"
                >
                  {isLoading ? 'Processing...' : 'Continue to Payment'}
                </button>
              </form>
            </div>
          ) : (
            /* Bank Transfer Details */
            <div className="bg-white rounded-2xl border border-secondary-100 p-6 shadow-sm">
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-xl font-bold text-secondary-900">Bank Transfer Details</h3>
                <Clock className="text-yellow-600" size={24} />
              </div>

              <div className="bg-yellow-50 border border-yellow-200 rounded-xl p-4 mb-6">
                <p className="text-sm text-yellow-800">
                  Transfer <strong>{formatCurrency(fundingDetails.amount)}</strong> to the account below using the reference number. Your account will be credited automatically within 10 minutes.
                </p>
              </div>

              <div className="space-y-4">
                <DetailRow label="Bank Name" value={fundingDetails.bank_details.bank_name} />
                <DetailRow label="Account Number" value={fundingDetails.bank_details.account_number} />
                <DetailRow label="Account Name" value={fundingDetails.bank_details.account_name} />
                <DetailRow label="Amount" value={formatCurrency(fundingDetails.amount)} />
                
                <div className="pt-4 border-t border-secondary-200">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm font-medium text-secondary-700">Payment Reference</p>
                      <p className="text-lg font-bold text-primary-600">{fundingDetails.reference}</p>
                    </div>
                    <button
                      onClick={() => copyToClipboard(fundingDetails.reference)}
                      className="btn btn-secondary"
                    >
                      <Copy size={18} className="mr-2" />
                      {copied ? 'Copied!' : 'Copy'}
                    </button>
                  </div>
                  <p className="text-xs text-red-600 mt-2">⚠️ Use this exact reference in your transfer</p>
                </div>
              </div>

              <button
                onClick={() => {
                  setFundingDetails(null);
                  fetchBalance(token);
                  getTransactions(token);
                }}
                className="btn btn-primary w-full mt-6"
              >
                I've Made the Transfer
              </button>
            </div>
          )}
        </div>

        {/* Transaction History Sidebar */}
        <div className="bg-white rounded-2xl border border-secondary-100 p-6 shadow-sm">
          <h3 className="text-lg font-bold text-secondary-900 mb-4">Recent Transactions</h3>
          
          {transactions.length === 0 ? (
            <div className="text-center py-8">
              <p className="text-secondary-500">No transactions yet</p>
            </div>
          ) : (
            <div className="space-y-3 max-h-[600px] overflow-y-auto">
              {transactions.slice(0, 10).map((txn) => (
                <div key={txn.transaction_id} className="p-3 rounded-lg bg-secondary-50 hover:bg-secondary-100 transition-colors">
                  <div className="flex items-start justify-between">
                    <div className="flex-grow">
                      <p className="text-sm font-medium text-secondary-900">{txn.description}</p>
                      <p className="text-xs text-secondary-500 mt-1">
                        {new Date(txn.created_at).toLocaleDateString('en-NG', {
                          month: 'short',
                          day: 'numeric',
                          hour: '2-digit',
                          minute: '2-digit'
                        })}
                      </p>
                    </div>
                    <div className="text-right ml-2">
                      <p className={`text-sm font-bold ${txn.amount >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                        {txn.amount >= 0 ? '+' : ''}{formatCurrency(Math.abs(txn.amount))}
                      </p>
                      <span className={`text-xs px-2 py-0.5 rounded-full ${getStatusBadge(txn.status)}`}>
                        {txn.status}
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

const DetailRow = ({ label, value }) => (
  <div className="flex justify-between items-center py-2">
    <span className="text-sm text-secondary-600">{label}</span>
    <span className="font-medium text-secondary-900">{value}</span>
  </div>
);

export default FundAccount;
