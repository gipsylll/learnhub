import { Link } from 'react-router-dom';
import { BookOpen } from 'lucide-react';

const Footer = () => {
  return (
    <footer className="bg-gray-900 text-white py-12">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          <div>
            <div className="flex items-center space-x-2 mb-4">
              <div className="bg-indigo-600 p-2 rounded-lg">
                <BookOpen className="h-6 w-6 text-white" />
              </div>
              <span className="text-2xl font-bold">LearnHub</span>
            </div>
            <p className="text-gray-400">
              Платформа для онлайн-обучения с качественными курсами и возможностями для карьерного роста.
            </p>
          </div>
          <div>
            <h3 className="font-semibold text-lg mb-4">Курсы</h3>
            <ul className="space-y-2 text-gray-400">
              <li>
                <Link to="/courses" className="hover:text-white transition-colors">
                  Все курсы
                </Link>
              </li>
              <li>
                <Link to="/courses?level=beginner" className="hover:text-white transition-colors">
                  Для начинающих
                </Link>
              </li>
              <li>
                <Link to="/courses?level=intermediate" className="hover:text-white transition-colors">
                  Средний уровень
                </Link>
              </li>
              <li>
                <Link to="/courses?level=advanced" className="hover:text-white transition-colors">
                  Продвинутый уровень
                </Link>
              </li>
            </ul>
          </div>
          <div>
            <h3 className="font-semibold text-lg mb-4">Компания</h3>
            <ul className="space-y-2 text-gray-400">
              <li>
                <a href="#" className="hover:text-white transition-colors">
                  О нас
                </a>
              </li>
              <li>
                <a href="#" className="hover:text-white transition-colors">
                  Карьера
                </a>
              </li>
              <li>
                <a href="#" className="hover:text-white transition-colors">
                  Контакты
                </a>
              </li>
              <li>
                <a href="#" className="hover:text-white transition-colors">
                  Блог
                </a>
              </li>
            </ul>
          </div>
          <div>
            <h3 className="font-semibold text-lg mb-4">Поддержка</h3>
            <ul className="space-y-2 text-gray-400">
              <li>
                <a href="#" className="hover:text-white transition-colors">
                  Центр помощи
                </a>
              </li>
              <li>
                <a href="#" className="hover:text-white transition-colors">
                  FAQ
                </a>
              </li>
              <li>
                <a href="#" className="hover:text-white transition-colors">
                  Политика конфиденциальности
                </a>
              </li>
              <li>
                <a href="#" className="hover:text-white transition-colors">
                  Условия использования
                </a>
              </li>
            </ul>
          </div>
        </div>
        <div className="border-t border-gray-800 mt-8 pt-8 text-center text-gray-400">
          <p>&copy; 2025 LearnHub. Все права защищены.</p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;


