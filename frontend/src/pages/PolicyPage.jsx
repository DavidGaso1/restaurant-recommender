import React from 'react';
import { ArrowLeft } from 'lucide-react';
import { Link } from 'react-router-dom';

const PolicyPage = ({ title, lastUpdated, children }) => {
  return (
    <div className="min-h-screen bg-secondary-50 py-12">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        <Link to="/" className="inline-flex items-center text-secondary-500 hover:text-primary-600 mb-8 transition-colors">
          <ArrowLeft size={20} className="mr-2" />
          Back to Home
        </Link>
        
        <div className="bg-white rounded-2xl shadow-sm border border-secondary-100 overflow-hidden">
          <div className="bg-primary-600 px-8 py-10 text-white">
            <h1 className="text-3xl md:text-4xl font-bold font-display mb-4">{title}</h1>
            {lastUpdated && (
              <p className="text-primary-100 opacity-90">Last updated: {lastUpdated}</p>
            )}
          </div>
          
          <div className="p-8 md:p-12 prose prose-lg prose-blue max-w-none text-secondary-600">
            {children}
          </div>
        </div>
      </div>
    </div>
  );
};

export default PolicyPage;
