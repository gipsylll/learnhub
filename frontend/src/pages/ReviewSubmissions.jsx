import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { FileText, Clock, CheckCircle, XCircle, AlertCircle, User, BookOpen } from 'lucide-react';
import { submissionService } from '../services/api';
import { useAuth } from '../contexts/AuthContext';

const ReviewSubmissions = () => {
  const { user } = useAuth();
  const [submissions, setSubmissions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all'); // all, submitted, under_review

  useEffect(() => {
    const fetchSubmissions = async () => {
      try {
        // Загружаем все submissions, которые можно проверить через review endpoint
        const response = await submissionService.getSubmissionsForReview();
        let allSubmissions = response.data.results || response.data || [];
        
        // Применяем фильтр
        if (filter === 'submitted') {
          allSubmissions = allSubmissions.filter(s => s.status === 'submitted');
        } else if (filter === 'under_review') {
          allSubmissions = allSubmissions.filter(s => s.status === 'under_review');
        }
        
        setSubmissions(allSubmissions);
      } catch (error) {
        console.error('Ошибка загрузки заданий на проверку:', error);
      } finally {
        setLoading(false);
      }
    };
    
    if (user) {
      fetchSubmissions();
    }
  }, [user, filter]);

  const getStatusColor = (status) => {
    const colors = {
      submitted: 'bg-blue-100 text-blue-800',
      under_review: 'bg-yellow-100 text-yellow-800',
      approved: 'bg-green-100 text-green-800',
      rejected: 'bg-red-100 text-red-800',
      needs_revision: 'bg-orange-100 text-orange-800',
    };
    return colors[status] || 'bg-gray-100 text-gray-800';
  };

  const getStatusText = (status) => {
    const texts = {
      submitted: 'Отправлено',
      under_review: 'На проверке',
      approved: 'Одобрено',
      rejected: 'Отклонено',
      needs_revision: 'Требует доработки',
    };
    return texts[status] || status;
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <p className="text-gray-600">Загрузка заданий на проверку...</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-4">Проверка заданий</h1>
          
          {/* Фильтры */}
          <div className="flex gap-3 mb-6">
            <button
              onClick={() => setFilter('all')}
              className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                filter === 'all'
                  ? 'bg-indigo-600 text-white'
                  : 'bg-white text-gray-700 hover:bg-gray-100'
              }`}
            >
              Все ({submissions.length})
            </button>
            <button
              onClick={() => setFilter('submitted')}
              className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                filter === 'submitted'
                  ? 'bg-indigo-600 text-white'
                  : 'bg-white text-gray-700 hover:bg-gray-100'
              }`}
            >
              Отправлено
            </button>
            <button
              onClick={() => setFilter('under_review')}
              className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                filter === 'under_review'
                  ? 'bg-indigo-600 text-white'
                  : 'bg-white text-gray-700 hover:bg-gray-100'
              }`}
            >
              На проверке
            </button>
          </div>
        </div>

        {submissions.length === 0 ? (
          <div className="bg-white rounded-lg shadow-sm p-8 text-center">
            <FileText className="h-16 w-16 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-600">Нет заданий на проверку</p>
          </div>
        ) : (
          <div className="space-y-4">
            {submissions.map((submission) => (
              <div
                key={submission.id}
                className="bg-white rounded-lg shadow-sm p-6 hover:shadow-md transition-shadow"
              >
                <div className="flex items-start justify-between mb-4">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <h3 className="text-lg font-semibold text-gray-900">
                        {submission.assignment_title || 'Задание'}
                      </h3>
                      <span
                        className={`px-3 py-1 rounded-full text-sm font-medium ${getStatusColor(
                          submission.status
                        )}`}
                      >
                        {getStatusText(submission.status)}
                      </span>
                    </div>
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm text-gray-600">
                      <div className="flex items-center">
                        <User className="h-4 w-4 mr-2" />
                        <span>Студент: {submission.user_username}</span>
                      </div>
                      {submission.submitted_at && (
                        <div className="flex items-center">
                          <Clock className="h-4 w-4 mr-2" />
                          <span>Отправлено: {new Date(submission.submitted_at).toLocaleString('ru-RU')}</span>
                        </div>
                      )}
                      {submission.assignment_title && (
                        <div className="flex items-center">
                          <BookOpen className="h-4 w-4 mr-2" />
                          <span>Задание: {submission.assignment_title}</span>
                        </div>
                      )}
                    </div>
                    {submission.content && (
                      <div className="mt-3 p-3 bg-gray-50 rounded-lg">
                        <p className="text-sm text-gray-700 line-clamp-2">
                          {submission.content}
                        </p>
                      </div>
                    )}
                    {submission.file && (
                      <div className="mt-2 flex items-center text-sm text-indigo-600">
                        <FileText className="h-4 w-4 mr-2" />
                        <span>Файл прикреплен</span>
                      </div>
                    )}
                  </div>
                  <Link
                    to={`/submissions/${submission.id}`}
                    className="ml-4 px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors font-medium"
                  >
                    Проверить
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

export default ReviewSubmissions;