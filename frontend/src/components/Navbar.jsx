import { useState, useEffect, useRef } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuthStore } from '@/store';
import { useOrderStore } from '@/stores/payment';
import { 
  Menu, X, User, LogOut, ChefHat, Search, Activity, ShoppingCart, 
  Settings, Bell, Moon, Sun, Palette, UserCog, Bot, ChevronDown 
} from 'lucide-react';
import { 
  ChangeNameModal, 
  ChangeAINameModal, 
  ThemeSettingsModal, 
  NotificationsModal, 
  AppSettingsModal,
  CharacterCustomizationModal
} from './SettingsModals';

const Navbar = () => {
  const { user, logout } = useAuthStore();
  const { cart } = useOrderStore();
  const location = useLocation();
  const navigate = useNavigate();
  const [isScrolled, setIsScrolled] = useState(false);
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const [isProfileOpen, setIsProfileOpen] = useState(false);
  const profileRef = useRef(null);

  // Modal states
  const [isChangeNameOpen, setIsChangeNameOpen] = useState(false);
  const [isChangeAINameOpen, setIsChangeAINameOpen] = useState(false);
  const [isCharacterOpen, setIsCharacterOpen] = useState(false);
  const [isThemeOpen, setIsThemeOpen] = useState(false);
  const [isNotificationsOpen, setIsNotificationsOpen] = useState(false);
  const [isAppSettingsOpen, setIsAppSettingsOpen] = useState(false);

  useEffect(() => {
    const handleScroll = () => {
      setIsScrolled(window.scrollY > 10);
    };
    window.addEventListener('scroll', handleScroll);
    
    // Click outside to close profile dropdown
    const handleClickOutside = (event) => {
      if (profileRef.current && !profileRef.current.contains(event.target)) {
        setIsProfileOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);

    return () => {
      window.removeEventListener('scroll', handleScroll);
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, []);

  const navLinks = [
    { name: 'Home', path: '/', icon: ChefHat },
    { name: 'Search', path: '/search', icon: Search },
    { name: 'NutriVoice', path: '/nutrivoice', icon: Bot },
  ];

  if (user) {
    navLinks.push({ name: 'Dashboard', path: '/dashboard', icon: Activity });
    navLinks.push({ name: 'Chat', path: '/chat', icon: Bot });
  }

  const isActive = (path) => location.pathname === path;

  const handleLogout = () => {
    logout();
    setIsProfileOpen(false);
    navigate('/signin');
  };

  const ProfileMenuItem = ({ icon: Icon, label, onClick, danger = false }) => (
    <button
      onClick={onClick}
      className={`w-full flex items-center space-x-3 px-4 py-2.5 text-sm transition-colors ${
        danger 
          ? 'text-red-600 hover:bg-red-50' 
          : 'text-secondary-700 hover:bg-secondary-50'
      }`}
    >
      <Icon size={18} />
      <span>{label}</span>
    </button>
  );

  return (
    <nav
      className={`fixed top-0 left-0 right-0 z-50 transition-all duration-300 ${
        isScrolled || isMobileMenuOpen
          ? 'bg-white/90 backdrop-blur-md border-b border-secondary-200 shadow-sm'
          : 'bg-transparent'
      }`}
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link to="/" className="flex items-center space-x-2 group">
            <div className="bg-primary-600 text-white p-1.5 rounded-lg group-hover:bg-primary-700 transition-colors shadow-lg shadow-primary-600/20">
              <ChefHat size={24} />
            </div>
            <span className="font-display font-bold text-xl text-secondary-900 tracking-tight">
              Nutri<span className="text-primary-600">Dine</span>
            </span>
          </Link>

          {/* Desktop Navigation */}
          <div className="hidden md:flex items-center space-x-2">
            {navLinks.map((link) => (
              <Link
                key={link.path}
                to={link.path}
                className={`flex items-center space-x-2 px-4 py-2 rounded-full text-sm font-medium transition-all duration-200 ${
                  isActive(link.path)
                    ? 'bg-primary-50 text-primary-700 shadow-sm'
                    : 'text-secondary-600 hover:bg-secondary-50 hover:text-secondary-900'
                }`}
              >
                <link.icon size={18} />
                <span>{link.name}</span>
              </Link>
            ))}
          </div>

          {/* Right Section */}
          <div className="hidden md:flex items-center space-x-6">
            {user && (
              <Link
                to="/cart"
                className="relative p-2 rounded-full text-secondary-600 hover:bg-secondary-100 hover:text-primary-600 transition-colors"
              >
                <ShoppingCart size={22} />
                {cart.length > 0 && (
                  <span className="absolute -top-1 -right-1 bg-primary-600 text-white text-[10px] font-bold rounded-full w-5 h-5 flex items-center justify-center border-2 border-white">
                    {cart.length}
                  </span>
                )}
              </Link>
            )}

            {user ? (
              <div className="relative" ref={profileRef}>
                <button
                  onClick={() => setIsProfileOpen(!isProfileOpen)}
                  className="flex items-center space-x-2 p-1 pl-2 pr-1 rounded-full border border-secondary-200 hover:border-secondary-300 hover:shadow-md transition-all bg-white"
                >
                  <span className="text-sm font-medium text-secondary-700 ml-2 max-w-[100px] truncate">
                    {user.name?.split(' ')[0] || 'User'}
                  </span>
                  <div className="w-8 h-8 rounded-full bg-primary-100 text-primary-600 flex items-center justify-center font-bold text-sm overflow-hidden border border-primary-200">
                    {user.avatar ? (
                      <img src={user.avatar} alt="Profile" className="w-full h-full object-cover" />
                    ) : (
                      user.name?.charAt(0).toUpperCase() || <User size={16} />
                    )}
                  </div>
                </button>

                {/* Profile Dropdown */}
                {isProfileOpen && (
                  <div className="absolute right-0 mt-2 w-64 bg-white rounded-2xl shadow-xl border border-secondary-100 overflow-hidden animate-in fade-in zoom-in-95 duration-200 origin-top-right">
                    <div className="p-4 border-b border-secondary-100 bg-secondary-50/50">
                      <p className="font-bold text-secondary-900">{user.name}</p>
                      <p className="text-xs text-secondary-500 truncate">{user.email}</p>
                    </div>
                    
                    <div className="py-2">
                      <ProfileMenuItem 
                        icon={User} 
                        label="Profile Settings" 
                        onClick={() => {
                          navigate('/profile');
                          setIsProfileOpen(false);
                        }} 
                      />
                      <ProfileMenuItem 
                        icon={UserCog} 
                        label="Change Name" 
                        onClick={() => {
                          setIsChangeNameOpen(true);
                          setIsProfileOpen(false);
                        }} 
                      />
                      <ProfileMenuItem 
                        icon={Bot} 
                        label="Change AI Name" 
                        onClick={() => {
                          setIsChangeAINameOpen(true);
                          setIsProfileOpen(false);
                        }} 
                      />
                      <ProfileMenuItem 
                        icon={Palette} 
                        label="Character Customization" 
                        onClick={() => {
                          setIsCharacterOpen(true);
                          setIsProfileOpen(false);
                        }} 
                      />
                    </div>

                    <div className="border-t border-secondary-100 py-2">
                      <ProfileMenuItem 
                        icon={Moon} 
                        label="Theme Settings" 
                        onClick={() => {
                          setIsThemeOpen(true);
                          setIsProfileOpen(false);
                        }} 
                      />
                      <ProfileMenuItem 
                        icon={Bell} 
                        label="Notifications" 
                        onClick={() => {
                          setIsNotificationsOpen(true);
                          setIsProfileOpen(false);
                        }} 
                      />
                      <ProfileMenuItem 
                        icon={Settings} 
                        label="App Settings" 
                        onClick={() => {
                          setIsAppSettingsOpen(true);
                          setIsProfileOpen(false);
                        }} 
                      />
                    </div>

                    <div className="border-t border-secondary-100 py-2 bg-red-50/30">
                      <ProfileMenuItem 
                        icon={LogOut} 
                        label="Sign Out" 
                        onClick={handleLogout} 
                        danger 
                      />
                    </div>
                  </div>
                )}
              </div>
            ) : (
              <Link to="/signin" className="btn btn-primary btn-sm rounded-full px-6">
                Sign In
              </Link>
            )}
          </div>

          {/* Mobile Menu Button */}
          <div className="md:hidden flex items-center space-x-4">
            {user && (
              <Link to="/cart" className="relative text-secondary-600">
                <ShoppingCart size={24} />
                {cart.length > 0 && (
                  <span className="absolute -top-2 -right-2 bg-primary-600 text-white text-[10px] font-bold rounded-full w-4 h-4 flex items-center justify-center">
                    {cart.length}
                  </span>
                )}
              </Link>
            )}
            <button
              onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
              className="p-2 rounded-lg text-secondary-600 hover:bg-secondary-100 transition-colors"
            >
              {isMobileMenuOpen ? <X size={24} /> : <Menu size={24} />}
            </button>
          </div>
        </div>
      </div>

      {/* Mobile Menu */}
      {isMobileMenuOpen && (
        <div className="md:hidden bg-white border-t border-secondary-100 animate-slide-up h-screen">
          <div className="px-4 pt-4 pb-6 space-y-2">
            {navLinks.map((link) => (
              <Link
                key={link.path}
                to={link.path}
                onClick={() => setIsMobileMenuOpen(false)}
                className={`flex items-center space-x-3 px-4 py-3 rounded-xl text-base font-medium ${
                  isActive(link.path)
                    ? 'bg-primary-50 text-primary-700'
                    : 'text-secondary-600 hover:bg-secondary-50'
                }`}
              >
                <link.icon size={20} />
                <span>{link.name}</span>
              </Link>
            ))}
            
            {user ? (
              <>
                <div className="border-t border-secondary-100 my-4 pt-4">
                  <p className="px-4 text-xs font-bold text-secondary-400 uppercase tracking-wider mb-2">Account</p>
                  <Link
                    to="/profile"
                    onClick={() => setIsMobileMenuOpen(false)}
                    className="flex items-center space-x-3 px-4 py-3 rounded-xl text-base font-medium text-secondary-600 hover:bg-secondary-50"
                  >
                    <User size={20} />
                    <span>Profile Settings</span>
                  </Link>
                  <button
                    onClick={() => {
                      handleLogout();
                      setIsMobileMenuOpen(false);
                    }}
                    className="w-full flex items-center space-x-3 px-4 py-3 rounded-xl text-base font-medium text-red-600 hover:bg-red-50"
                  >
                    <LogOut size={20} />
                    <span>Sign Out</span>
                  </button>
                </div>
              </>
            ) : (
              <Link
                to="/signin"
                onClick={() => setIsMobileMenuOpen(false)}
                className="block w-full text-center mt-6 btn btn-primary rounded-xl py-3"
              >
                Sign In
              </Link>
            )}
          </div>
        </div>
      )}
      {/* Settings Modals */}
      <ChangeNameModal 
        isOpen={isChangeNameOpen} 
        onClose={() => setIsChangeNameOpen(false)} 
      />
      <ChangeAINameModal 
        isOpen={isChangeAINameOpen} 
        onClose={() => setIsChangeAINameOpen(false)} 
      />
      <CharacterCustomizationModal 
        isOpen={isCharacterOpen} 
        onClose={() => setIsCharacterOpen(false)} 
      />
      <ThemeSettingsModal 
        isOpen={isThemeOpen} 
        onClose={() => setIsThemeOpen(false)} 
      />
      <NotificationsModal 
        isOpen={isNotificationsOpen} 
        onClose={() => setIsNotificationsOpen(false)} 
      />
      <AppSettingsModal 
        isOpen={isAppSettingsOpen} 
        onClose={() => setIsAppSettingsOpen(false)} 
      />
    </nav>
  );
};

export default Navbar;
