import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Search, BookOpen, Menu, X, User } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

const Header = () => {
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  return (
    <header className="bg-white shadow-sm sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-20 py-3">
          <Link to="/" className="flex items-center space-x-3">
            <div className="bg-indigo-600 p-2 rounded-lg">
              <BookOpen className="h-6 w-6 text-white" />
            </div>
            <span className="text-2xl font-bold text-gray-900">LearnHub</span>
          </Link>

          <nav className="hidden lg:flex items-center gap-1">
            <Link to="/" className="px-4 py-2 text-gray-700 hover:text-indigo-600 hover:bg-indigo-50 rounded-lg font-medium transition-colors">
              Главная
            </Link>
            <Link to="/courses" className="px-4 py-2 text-gray-700 hover:text-indigo-600 hover:bg-indigo-50 rounded-lg font-medium transition-colors">
              Курсы
            </Link>
            {user && (
              <>
                <Link to="/my-courses" className="px-4 py-2 text-gray-700 hover:text-indigo-600 hover:bg-indigo-50 rounded-lg font-medium transition-colors">
                  Мои курсы
                </Link>
                <Link to="/submissions" className="px-4 py-2 text-gray-700 hover:text-indigo-600 hover:bg-indigo-50 rounded-lg font-medium transition-colors">
                  Задания
                </Link>
                {(user.role === 'instructor' || user.role === 'admin') && (
                  <>
                    <Link to="/teacher/dashboard" className="px-4 py-2 text-gray-700 hover:text-indigo-600 hover:bg-indigo-50 rounded-lg font-medium transition-colors">
                      Управление курсами
                    </Link>
                    <Link to="/review-submissions" className="px-4 py-2 text-gray-700 hover:text-indigo-600 hover:bg-indigo-50 rounded-lg font-medium transition-colors">
                      Проверка заданий
                    </Link>
                  </>
                )}
                <Link to="/certificates" className="px-4 py-2 text-gray-700 hover:text-indigo-600 hover:bg-indigo-50 rounded-lg font-medium transition-colors">
                  Сертификаты
                </Link>
              </>
            )}
          </nav>

          <div className="flex items-center space-x-4">
            <div className="relative hidden sm:block">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-4 w-4" />
              <input
                type="text"
                placeholder="Поиск курсов..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyPress={(e) => {
                  if (e.key === 'Enter' && searchQuery) {
                    navigate(`/courses?search=${encodeURIComponent(searchQuery)}`);
                  }
                }}
                className="pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 w-64"
              />
            </div>

            {user ? (
              <div className="flex items-center space-x-4">
                <Link
                  to="/profile"
                  className="flex items-center space-x-2 text-gray-700 hover:text-indigo-600"
                >
                  <User className="h-5 w-5" />
                  <span className="hidden md:block">
                    {user.profile?.display_name || user.profile?.username || user.username || 'Пользователь'}
                  </span>
                </Link>
                <button
                  onClick={handleLogout}
                  className="bg-gray-600 text-white px-4 py-2 rounded-lg hover:bg-gray-700 transition-colors font-medium"
                >
                  Выход
                </button>
              </div>
            ) : (
              <>
                <Link
                  to="/login"
                  className="hidden md:block bg-indigo-600 text-white px-4 py-2 rounded-lg hover:bg-indigo-700 transition-colors font-medium"
                >
                  Вход
                </Link>
                <button
                  className="md:hidden text-gray-700"
                  onClick={() => setIsMenuOpen(!isMenuOpen)}
                >
                  {isMenuOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
                </button>
              </>
            )}
          </div>
        </div>
      </div>

      {isMenuOpen && (
        <div className="md:hidden bg-white border-t">
          <div className="px-4 py-2 space-y-2">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-4 w-4" />
              <input
                type="text"
                placeholder="Поиск курсов..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 w-full"
              />
            </div>
            <nav className="pt-4 space-y-2">
              <Link
                to="/"
                className="block py-2 text-gray-700 hover:text-indigo-600 font-medium"
                onClick={() => setIsMenuOpen(false)}
              >
                Главная
              </Link>
              <Link
                to="/courses"
                className="block py-2 text-gray-700 hover:text-indigo-600 font-medium"
                onClick={() => setIsMenuOpen(false)}
              >
                Курсы
              </Link>
              {user && (
                <>
                  <Link
                    to="/my-courses"
                    className="block py-2 text-gray-700 hover:text-indigo-600 font-medium"
                    onClick={() => setIsMenuOpen(false)}
                  >
                    Мои курсы
                  </Link>
                  <Link
                    to="/submissions"
                    className="block py-2 text-gray-700 hover:text-indigo-600 font-medium"
                    onClick={() => setIsMenuOpen(false)}
                  >
                    Задания
                  </Link>
                  {(user.role === 'instructor' || user.role === 'admin') && (
                    <>
                      <Link
                        to="/teacher/dashboard"
                        className="block py-2 text-gray-700 hover:text-indigo-600 font-medium"
                        onClick={() => setIsMenuOpen(false)}
                      >
                        Управление курсами
                      </Link>
                      <Link
                        to="/review-submissions"
                        className="block py-2 text-gray-700 hover:text-indigo-600 font-medium"
                        onClick={() => setIsMenuOpen(false)}
                      >
                        Проверка заданий
                      </Link>
                    </>
                  )}
                  <Link
                    to="/certificates"
                    className="block py-2 text-gray-700 hover:text-indigo-600 font-medium"
                    onClick={() => setIsMenuOpen(false)}
                  >
                    Сертификаты
                  </Link>
                </>
              )}
            </nav>
            {!user && (
              <Link
                to="/login"
                className="block w-full bg-indigo-600 text-white px-4 py-2 rounded-lg hover:bg-indigo-700 transition-colors font-medium mt-4 text-center"
                onClick={() => setIsMenuOpen(false)}
              >
                Вход
              </Link>
            )}
          </div>
        </div>
      )}
    </header>
  );
};

export default Header;


