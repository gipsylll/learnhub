import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { BookOpen, Clock, CheckCircle, Play, TrendingUp } from 'lucide-react';
import { enrollmentService } from '../services/api';
import { useAuth } from '../contexts/AuthContext';

const MyCourses = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [enrollments, setEnrollments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    if (!user) {
      navigate('/login');
      return;
    }

    const fetchEnrollments = async () => {
      try {
        const params = filter !== 'all' ? { status: filter } : {};
        const response = await enrollmentService.getEnrollments(params);
        setEnrollments(response.data);
      } catch (error) {
        console.error('Ошибка загрузки записей:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchEnrollments();
  }, [user, filter, navigate]);

  const getStatusBadge = (status) => {
    const badges = {
      active: { text: 'Активен', color: 'bg-blue-100 text-blue-800' },
      completed: { text: 'Завершен', color: 'bg-green-100 text-green-800' },
      dropped: { text: 'Прерван', color: 'bg-gray-100 text-gray-800' },
      failed: { text: 'Не пройден', color: 'bg-red-100 text-red-800' },
    };
    const badge = badges[status] || badges.active;
    return (
      <span className={`px-3 py-1 rounded-full text-sm font-medium ${badge.color}`}>
        {badge.text}
      </span>
    );
  };

  if (!user) {
    return null;
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mb-8">
          <h1 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">Мои курсы</h1>
          <p className="text-gray-600">Продолжайте обучение с того места, где остановились</p>
        </div>

        <div className="bg-white rounded-lg shadow-sm p-6 mb-8">
          <div className="flex flex-wrap gap-2">
            {['all', 'active', 'completed'].map((status) => (
              <button
                key={status}
                onClick={() => setFilter(status)}
                className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                  filter === status
                    ? 'bg-indigo-600 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                {status === 'all' && 'Все'}
                {status === 'active' && 'Активные'}
                {status === 'completed' && 'Завершенные'}
              </button>
            ))}
          </div>
        </div>

        {loading ? (
          <div className="text-center py-12">
            <p className="text-gray-600">Загрузка курсов...</p>
          </div>
        ) : enrollments.length === 0 ? (
          <div className="text-center py-12 bg-white rounded-lg shadow-sm">
            <BookOpen className="h-16 w-16 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-600 text-lg mb-4">У вас пока нет записей на курсы</p>
            <Link
              to="/courses"
              className="inline-block bg-indigo-600 text-white px-6 py-3 rounded-lg hover:bg-indigo-700 transition-colors font-medium"
            >
              Изучить курсы
            </Link>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {enrollments.map((enrollment) => (
              <div
                key={enrollment.id}
                className="bg-white rounded-xl shadow-sm hover:shadow-lg transition-shadow overflow-hidden"
              >
                <div className="relative">
                  <div className="w-full h-48 bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center">
                    <BookOpen className="h-16 w-16 text-white opacity-50" />
                  </div>
                  <div className="absolute top-4 right-4">
                    {getStatusBadge(enrollment.status)}
                  </div>
                </div>
                <div className="p-6">
                  <h3 className="text-xl font-bold text-gray-900 mb-2">{enrollment.course?.title}</h3>
                  <div className="flex items-center justify-between text-sm text-gray-500 mb-4">
                    <div className="flex items-center">
                      <Clock className="h-4 w-4 mr-1" />
                      {new Date(enrollment.enrolled_at).toLocaleDateString('ru-RU')}
                    </div>
                    {enrollment.final_grade && (
                      <div className="flex items-center font-semibold text-indigo-600">
                        <TrendingUp className="h-4 w-4 mr-1" />
                        {enrollment.final_grade}%
                      </div>
                    )}
                  </div>
                  <Link
                    to={`/my-courses/${enrollment.id}`}
                    className="w-full bg-indigo-600 text-white py-2 rounded-lg hover:bg-indigo-700 transition-colors font-medium flex items-center justify-center"
                  >
                    {enrollment.status === 'completed' ? (
                      <>
                        <CheckCircle className="h-5 w-5 mr-2" />
                        Просмотреть
                      </>
                    ) : (
                      <>
                        <Play className="h-5 w-5 mr-2" />
                        Продолжить обучение
                      </>
                    )}
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default MyCourses;


