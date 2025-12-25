import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { FileText, Upload, Clock, CheckCircle, XCircle, AlertCircle } from 'lucide-react';
import { submissionService, assignmentService } from '../services/api';
import { useAuth } from '../contexts/AuthContext';

const Submissions = () => {
  const { assignmentId } = useParams();
  const { user } = useAuth();
  const [submissions, setSubmissions] = useState([]);
  const [assignment, setAssignment] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        if (assignmentId) {
          const [submissionsResponse, assignmentResponse] = await Promise.all([
            submissionService.getSubmissions({ assignment: assignmentId }),
            assignmentService.getAssignment(assignmentId),
          ]);
          setSubmissions(submissionsResponse.data.results || submissionsResponse.data || []);
          setAssignment(assignmentResponse.data);
        } else {
          const response = await submissionService.getSubmissions();
          setSubmissions(response.data.results || response.data || []);
        }
      } catch (error) {
        console.error('Ошибка загрузки submissions:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [assignmentId]);

  const getStatusColor = (status) => {
    const colors = {
      draft: 'bg-gray-100 text-gray-800',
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
      draft: 'Черновик',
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
        <p className="text-gray-600">Загрузка...</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            {assignment ? `Задания: ${assignment.title}` : 'Мои задания'}
          </h1>
          {assignment && (
            <p className="text-gray-600">{assignment.description}</p>
          )}
        </div>

        {submissions.length === 0 ? (
          <div className="bg-white rounded-lg shadow-sm p-8 text-center">
            <FileText className="h-16 w-16 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-600 mb-4">Нет отправленных заданий</p>
            {assignment && user?.role === 'student' && (
              <Link
                to={`/assignments/${assignment.id}/submit`}
                className="inline-flex items-center px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700"
              >
                <Upload className="h-5 w-5 mr-2" />
                Отправить задание
              </Link>
            )}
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
                    <div className="flex items-center gap-4 text-sm text-gray-600">
                      <span>Студент: {submission.user_username}</span>
                      {submission.submitted_at && (
                        <span className="flex items-center">
                          <Clock className="h-4 w-4 mr-1" />
                          {new Date(submission.submitted_at).toLocaleDateString('ru-RU')}
                        </span>
                      )}
                      {submission.score !== null && (
                        <span className="flex items-center font-semibold">
                          Оценка: {submission.score}
                        </span>
                      )}
                    </div>
                  </div>
                  <Link
                    to={`/submissions/${submission.id}`}
                    className="text-indigo-600 hover:text-indigo-700 font-medium"
                  >
                    Подробнее →
                  </Link>
                </div>
                {submission.feedback && (
                  <div className="mt-4 p-4 bg-gray-50 rounded-lg">
                    <p className="text-sm text-gray-700">
                      <strong>Комментарий:</strong> {submission.feedback}
                    </p>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default Submissions;

