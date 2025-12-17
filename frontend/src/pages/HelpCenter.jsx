import React from 'react';
import { Search, Book, MessageCircle, FileText, Shield, CreditCard } from 'lucide-react';
import { Link } from 'react-router-dom';

const HelpCenter = () => {
  return (
    <div className="min-h-screen bg-secondary-50">
      {/* Hero Search */}
      <div className="bg-primary-600 py-16 px-4 sm:px-6 lg:px-8 text-center text-white">
        <h1 className="text-3xl font-bold mb-4">How can we help you?</h1>
        <div className="max-w-2xl mx-auto relative">
          <input
            type="text"
            placeholder="Search for help articles..."
            className="w-full pl-12 pr-4 py-4 rounded-xl text-secondary-900 focus:outline-none shadow-lg"
          />
          <Search className="absolute left-4 top-4 text-secondary-400" size={24} />
        </div>
      </div>

      {/* Quick Links Grid */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 -mt-8">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <HelpCard 
            icon={<Book className="text-blue-500" />}
            title="Getting Started"
            description="New to NutriDine? Learn the basics here."
            link="/faq"
          />
          <HelpCard 
            icon={<Shield className="text-red-500" />}
            title="Privacy & Security"
            description="How we protect your data and privacy."
            link="/privacy-policy"
          />
          <HelpCard 
            icon={<MessageCircle className="text-teal-500" />}
            title="Contact Support"
            description="Can't find what you need? Talk to us."
            link="/contact"
          />
        </div>
      </div>

      {/* Contact CTA */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 text-center">
        <h2 className="text-2xl font-bold text-secondary-900 mb-4">Still need help?</h2>
        <p className="text-secondary-600 mb-8">Our support team is available 24/7 to assist you.</p>
        <Link to="/contact" className="inline-flex items-center justify-center px-8 py-3 border border-transparent text-base font-medium rounded-xl text-white bg-primary-600 hover:bg-primary-700 md:py-4 md:text-lg md:px-10 shadow-lg hover:shadow-xl transition-all">
          Contact Support
        </Link>
      </div>
    </div>
  );
};

const HelpCard = ({ icon, title, description, link }) => (
  <Link to={link} className="bg-white p-6 rounded-xl shadow-sm border border-secondary-100 hover:shadow-md transition-all hover:-translate-y-1 block group">
    <div className="w-12 h-12 bg-secondary-50 rounded-lg flex items-center justify-center mb-4 group-hover:bg-primary-50 transition-colors">
      {React.cloneElement(icon, { size: 24 })}
    </div>
    <h3 className="text-lg font-bold text-secondary-900 mb-2 group-hover:text-primary-600 transition-colors">{title}</h3>
    <p className="text-secondary-600 text-sm">{description}</p>
  </Link>
);

const UserIcon = (props) => (
  <svg
    {...props}
    xmlns="http://www.w3.org/2000/svg"
    width="24"
    height="24"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2" />
    <circle cx="12" cy="7" r="4" />
  </svg>
)

export default HelpCenter;
