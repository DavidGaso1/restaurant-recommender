import { ChefHat, Github, Twitter, Instagram } from 'lucide-react';
import { Link } from 'react-router-dom';

const Footer = () => {
  return (
    <footer className="bg-white border-t border-secondary-200 pt-12 pb-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
          {/* Brand */}
          <div className="col-span-1 md:col-span-1">
            <div className="flex items-center space-x-2 mb-4">
              <div className="bg-primary-600 text-white p-1.5 rounded-lg">
                <ChefHat size={20} />
              </div>
              <span className="font-display font-bold text-lg text-secondary-900">
                Nutri<span className="text-primary-600">Dine</span>
              </span>
            </div>
            <p className="text-secondary-500 text-sm leading-relaxed">
              AI-powered restaurant recommendations tailored to your health goals and taste preferences.
            </p>
          </div>

          {/* Links */}
          <div>
            <h4 className="font-bold text-secondary-900 mb-4">Product</h4>
            <ul className="space-y-2 text-sm text-secondary-600">
              <li><Link to="/food-examiner" className="hover:text-primary-600 transition-colors">Food Examiner</Link></li>
              <li><Link to="/help" className="hover:text-primary-600 transition-colors">Help Center</Link></li>
              <li><Link to="/faq" className="hover:text-primary-600 transition-colors">FAQ</Link></li>
            </ul>
          </div>

          <div>
            <h4 className="font-bold text-secondary-900 mb-4">Company</h4>
            <ul className="space-y-2 text-sm text-secondary-600">
              <li><Link to="/about" className="hover:text-primary-600 transition-colors">About</Link></li>
              <li><Link to="/blog" className="hover:text-primary-600 transition-colors">Blog</Link></li>
              <li><Link to="/contact" className="hover:text-primary-600 transition-colors">Contact</Link></li>
              <li><Link to="/testimonials" className="hover:text-primary-600 transition-colors">Testimonials</Link></li>
            </ul>
          </div>

          <div>
            <h4 className="font-bold text-secondary-900 mb-4">Legal</h4>
            <ul className="space-y-2 text-sm text-secondary-600">
              <li><Link to="/privacy-policy" className="hover:text-primary-600 transition-colors">Privacy</Link></li>
              <li><Link to="/terms-of-service" className="hover:text-primary-600 transition-colors">Terms</Link></li>
              <li><Link to="/cookie-policy" className="hover:text-primary-600 transition-colors">Cookie Policy</Link></li>
              <li><Link to="/payment-policy" className="hover:text-primary-600 transition-colors">Payment Policy</Link></li>
              <li><Link to="/refund-policy" className="hover:text-primary-600 transition-colors">Refund Policy</Link></li>
              <li><Link to="/security-policy" className="hover:text-primary-600 transition-colors">Security Policy</Link></li>
            </ul>
          </div>
        </div>

        <div className="border-t border-secondary-100 pt-8 flex flex-col md:flex-row justify-between items-center">
          <p className="text-secondary-400 text-sm text-center md:text-left mb-4 md:mb-0">
            © {new Date().getFullYear()} NutriDine. All rights reserved.
          </p>
          <div className="flex space-x-4 text-secondary-400">
            <a href="#" className="hover:text-secondary-600 transition-colors"><Github size={20} /></a>
            <a href="#" className="hover:text-secondary-600 transition-colors"><Twitter size={20} /></a>
            <a href="#" className="hover:text-secondary-600 transition-colors"><Instagram size={20} /></a>
          </div>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
