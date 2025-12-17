import React, { useState } from 'react';
import { ChevronDown, ChevronUp, Search } from 'lucide-react';

const FAQ = () => {
  const [searchTerm, setSearchTerm] = useState('');
  
  const faqs = [
    {
      category: "General",
      questions: [
        { q: "What is NutriDine?", a: "NutriDine is an AI-powered restaurant recommendation platform that helps you find meals tailored to your health goals and dietary preferences." },
        { q: "Is NutriDine free to use?", a: "Yes, the basic features of NutriDine are free. We also offer a premium subscription for advanced health insights and personalized meal planning." },
      ]
    },
    {
      category: "Account & Privacy",
      questions: [
        { q: "How do I reset my password?", a: "You can reset your password by going to the Sign In page and clicking on 'Forgot Password'. Follow the instructions sent to your email." },
        { q: "Is my health data secure?", a: "Absolutely. We use bank-level encryption to protect your personal and health data. We never share your data with third parties without your explicit consent." },
      ]
    },
    {
      category: "Orders & Payments",
      questions: [
        { q: "What payment methods do you accept?", a: "We accept all major credit cards, debit cards, and digital wallets like Apple Pay and Google Pay." },
        { q: "Can I cancel an order?", a: "You can cancel an order within 5 minutes of placing it. After that, please contact support for assistance." },
      ]
    }
  ];

  const filteredFaqs = faqs.map(cat => ({
    ...cat,
    questions: cat.questions.filter(q => 
      q.q.toLowerCase().includes(searchTerm.toLowerCase()) || 
      q.a.toLowerCase().includes(searchTerm.toLowerCase())
    )
  })).filter(cat => cat.questions.length > 0);

  return (
    <div className="min-h-screen bg-secondary-50 py-12">
      <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-12">
          <h1 className="text-3xl font-bold text-secondary-900 mb-4">Frequently Asked Questions</h1>
          <p className="text-secondary-600">Find answers to common questions about NutriDine.</p>
          
          <div className="mt-8 relative max-w-lg mx-auto">
            <input
              type="text"
              placeholder="Search for answers..."
              className="w-full pl-12 pr-4 py-3 rounded-xl border border-secondary-200 focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none shadow-sm"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
            <Search className="absolute left-4 top-3.5 text-secondary-400" size={20} />
          </div>
        </div>

        <div className="space-y-8">
          {filteredFaqs.map((category, idx) => (
            <div key={idx}>
              <h2 className="text-xl font-bold text-secondary-900 mb-4">{category.category}</h2>
              <div className="space-y-4">
                {category.questions.map((faq, i) => (
                  <FAQItem key={i} question={faq.q} answer={faq.a} />
                ))}
              </div>
            </div>
          ))}
          
          {filteredFaqs.length === 0 && (
            <div className="text-center py-12">
              <p className="text-secondary-500">No results found for "{searchTerm}"</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

const FAQItem = ({ question, answer }) => {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <div className="bg-white rounded-xl border border-secondary-100 overflow-hidden transition-all duration-200">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full px-6 py-4 flex items-center justify-between text-left hover:bg-secondary-50 transition-colors"
      >
        <span className="font-medium text-secondary-900">{question}</span>
        {isOpen ? <ChevronUp size={20} className="text-secondary-400" /> : <ChevronDown size={20} className="text-secondary-400" />}
      </button>
      {isOpen && (
        <div className="px-6 pb-4 text-secondary-600 leading-relaxed border-t border-secondary-50 pt-4">
          {answer}
        </div>
      )}
    </div>
  );
};

export default FAQ;
