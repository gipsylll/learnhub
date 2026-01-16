import { useEffect, useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import {
  FileText,
  Upload,
  CheckCircle,
  XCircle,
  Clock,
  Download,
  ArrowLeft,
  Edit,
  Save,
} from 'lucide-react';
import { submissionService, assignmentService } from '../services/api';
import { useAuth } from '../contexts/AuthContext';

const SubmissionDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [submission, setSubmission] = useState(null);
  const [assignment, setAssignment] = useState(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [reviewing, setReviewing] = useState(false);
  const [editing, setEditing] = useState(false);
  const [editContent, setEditContent] = useState('');
  const [editFile, setEditFile] = useState(null);
  const [saving, setSaving] = useState(false);
  const [reviewData, setReviewData] = useState({
    status: 'approved',
    score: '',
    feedback: '',
  });

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await submissionService.getSubmission(id);
        setSubmission(response.data);
        setEditContent(response.data.content || '');
        // Не включаем автоматически режим редактирования для черновиков
        if (response.data.assignment) {
          const assignmentResponse = await assignmentService.getAssignment(
            response.data.assignment
          );
          setAssignment(assignmentResponse.data);
        }
      } catch (error) {
        console.error('Ошибка загрузки submission:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [id]);
  
  // Обновляем editContent когда submission изменяется
  useEffect(() => {
    if (submission) {
      setEditContent(submission.content || '');
    }
  }, [submission]);

  const handleSave = async (shouldSubmit = false) => {
    // Проверяем наличие ответа только если отправляем
    if (shouldSubmit) {
      const hasContent = editContent && editContent.trim();
      const hasFile = editFile !== null || submission?.file;
      if (!hasContent && !hasFile) {
        alert('Необходимо указать либо текстовый ответ, либо загрузить файл');
        return;
      }
    }

    setSaving(true);
    if (shouldSubmit) {
      setSubmitting(true);
    }

    try {
      const updateData = {};
      if (editContent !== undefined) updateData.content = editContent;
      if (editFile !== undefined) {
        updateData.file = editFile;
      }

      // Для черновиков обновляем через updateSubmission
      if (submission?.status === 'draft') {
        if (Object.keys(updateData).length > 0) {
          await submissionService.updateSubmission(id, updateData);
        }
        
        if (shouldSubmit) {
          await submissionService.submitSubmission(id);
          navigate('/submissions');
        } else {
          // Обновляем данные после сохранения
          const response = await submissionService.getSubmission(id);
          setSubmission(response.data);
          setEditing(false);
          setEditFile(null);
        }
      } else {
        // Для пересдачи используем resubmitSubmission - он сам сохраняет и отправляет
        // Если нужно только сохранить без отправки, не делаем запрос (редактирование локально)
        if (shouldSubmit) {
          await submissionService.resubmitSubmission(id, updateData);
          navigate('/submissions');
        } else {
          // Для статусов, которые не draft, просто закрываем редактирование
          // Данные сохранятся при отправке через resubmitSubmission
          setEditing(false);
          setEditFile(null);
        }
      }
    } catch (error) {
      alert(error.response?.data?.detail || 'Ошибка сохранения задания');
    } finally {
      setSaving(false);
      setSubmitting(false);
    }
  };

  const handleSubmit = async () => {
    if (!window.confirm('Отправить задание на проверку?')) return;
    await handleSave(true);
  };

  const handleResubmit = () => {
    if (!window.confirm('Вы уверены, что хотите пересдать задание? Текущие ответы будут заменены.')) return;
    setEditing(true);
    setEditContent('');
    setEditFile(null);
  };

  const handleReview = async (e) => {
    e.preventDefault();
    setReviewing(true);
    try {
      await submissionService.reviewSubmission(id, {
        status: reviewData.status,
        score: reviewData.score ? parseFloat(reviewData.score) : null,
        feedback: reviewData.feedback,
      });
      navigate('/submissions');
    } catch (error) {
      alert(error.response?.data?.detail || 'Ошибка проверки задания');
    } finally {
      setReviewing(false);
    }
  };

  // Проверяем, может ли пользователь ревьюить это submission
  const canReview = submission?.can_review || false;
  const isOwner = submission && String(submission.user) === String(user?.id);

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <p className="text-gray-600">Загрузка...</p>
      </div>
    );
  }

  if (!submission) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <p className="text-gray-600">Задание не найдено</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        <Link
          to="/submissions"
          className="inline-flex items-center text-indigo-600 hover:text-indigo-700 mb-6"
        >
          <ArrowLeft className="h-5 w-5 mr-2" />
          Назад к заданиям
        </Link>

        <div className="bg-white rounded-lg shadow-sm p-6 mb-6">
          <div className="flex items-start justify-between mb-4">
            <div>
              <h1 className="text-2xl font-bold text-gray-900 mb-2">
                {assignment?.title || 'Задание'}
              </h1>
              <div className="flex items-center gap-4 text-sm text-gray-600">
                <span>Студент: {submission.user_username}</span>
                <span
                  className={`px-3 py-1 rounded-full text-sm font-medium ${
                    submission.status === 'approved'
                      ? 'bg-green-100 text-green-800'
                      : submission.status === 'rejected'
                      ? 'bg-red-100 text-red-800'
                      : 'bg-yellow-100 text-yellow-800'
                  }`}
                >
                  {submission.status === 'approved' && 'Одобрено'}
                  {submission.status === 'rejected' && 'Отклонено'}
                  {submission.status === 'submitted' && 'Отправлено'}
                  {submission.status === 'under_review' && 'На проверке'}
                  {submission.status === 'needs_revision' && 'Требует доработки'}
                  {submission.status === 'draft' && 'Черновик'}
                </span>
              </div>
            </div>
          </div>

          {assignment?.description && (
            <div className="mb-6 p-4 bg-gray-50 rounded-lg">
              <p className="text-gray-700">{assignment.description}</p>
            </div>
          )}

          <div className="mb-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-3">Ответ студента</h2>
            
            {editing && isOwner && submission.status === 'draft' ? (
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Текстовый ответ
                  </label>
                  <textarea
                    value={editContent}
                    onChange={(e) => setEditContent(e.target.value)}
                    rows={10}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500"
                    placeholder="Введите ваш ответ здесь..."
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Или загрузите файл
                  </label>
                  <div className="flex items-center gap-4">
                    <label className="flex items-center px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 cursor-pointer">
                      <Upload className="h-5 w-5 mr-2" />
                      Выбрать файл
                      <input
                        type="file"
                        onChange={(e) => setEditFile(e.target.files[0])}
                        className="hidden"
                      />
                    </label>
                    {editFile && (
                      <span className="text-gray-700 flex items-center">
                        <FileText className="h-5 w-5 mr-2" />
                        {editFile.name}
                      </span>
                    )}
                    {submission.file && !editFile && (
                      <div className="flex items-center gap-2 text-gray-600">
                        <FileText className="h-5 w-5" />
                        <span>{submission.file.split('/').pop()}</span>
                        <span className="text-sm text-gray-500">(текущий файл)</span>
                        <button
                          type="button"
                          onClick={() => setEditFile(null)}
                          className="ml-2 text-sm text-red-600 hover:text-red-700"
                        >
                          Удалить
                        </button>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ) : (
              <>
                {submission.content && (
                  <div className="p-4 bg-gray-50 rounded-lg mb-4">
                    <p className="text-gray-700 whitespace-pre-wrap">{submission.content}</p>
                  </div>
                )}
                {submission.file && (
                  <div className="flex items-center gap-2 p-4 bg-gray-50 rounded-lg">
                    <FileText className="h-5 w-5 text-gray-600" />
                    <span className="text-gray-700">{submission.file.split('/').pop()}</span>
                    <a
                      href={submission.file}
                      download
                      className="ml-auto text-indigo-600 hover:text-indigo-700"
                    >
                      <Download className="h-5 w-5" />
                    </a>
                  </div>
                )}
                {isOwner && submission.status === 'draft' && !editing && (
                  <div className="mt-4">
                    <button
                      onClick={handleSubmit}
                      disabled={submitting || (!submission.content && !submission.file)}
                      className="flex items-center justify-center w-full px-6 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors font-medium"
                    >
                      <Upload className="h-5 w-5 mr-2" />
                      {submitting ? 'Отправка...' : 'Отправить задание на проверку'}
                    </button>
                    {(!submission.content && !submission.file) && (
                      <p className="mt-2 text-sm text-gray-500 text-center">
                        Для отправки необходимо указать текстовый ответ или загрузить файл
                      </p>
                    )}
                  </div>
                )}
              </>
            )}
          </div>

          {submission.score !== null && (
            <div className="mb-6 p-4 bg-indigo-50 rounded-lg">
              <div className="flex items-center justify-between">
                <span className="text-lg font-semibold text-gray-900">Оценка</span>
                <span className="text-2xl font-bold text-indigo-600">
                  {submission.score} / {assignment?.max_points || 100}
                </span>
              </div>
            </div>
          )}

          {submission.feedback && (
            <div className="mb-6 p-4 bg-yellow-50 rounded-lg">
              <h3 className="font-semibold text-gray-900 mb-2">Комментарий преподавателя</h3>
              <p className="text-gray-700 whitespace-pre-wrap">{submission.feedback}</p>
            </div>
          )}

          {isOwner && submission.status === 'draft' && editing && (
            <div className="flex flex-wrap gap-3 mt-6 pt-6 border-t border-gray-200">
              <button
                onClick={() => handleSave(false)}
                disabled={saving || submitting}
                className="flex items-center justify-center px-6 py-2.5 bg-gray-600 text-white rounded-lg hover:bg-gray-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors font-medium"
              >
                <Save className="h-4 w-4 mr-2" />
                {saving ? 'Сохранение...' : 'Сохранить черновик'}
              </button>
              <button
                onClick={() => {
                  setEditing(false);
                  setEditContent(submission.content || '');
                  setEditFile(null);
                }}
                disabled={saving || submitting}
                className="flex items-center justify-center px-6 py-2.5 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 disabled:opacity-50 disabled:cursor-not-allowed transition-colors font-medium"
              >
                Отмена
              </button>
              <button
                onClick={handleSubmit}
                disabled={saving || submitting}
                className="flex items-center justify-center px-6 py-2.5 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors font-medium ml-auto"
              >
                <Upload className="h-4 w-4 mr-2" />
                {submitting ? 'Отправка...' : 'Отправить на проверку'}
              </button>
            </div>
          )}

          {isOwner && submission.status === 'draft' && !editing && (
            <div className="flex gap-3 mt-6 pt-6 border-t border-gray-200">
              <button
                onClick={() => setEditing(true)}
                className="flex items-center justify-center px-6 py-2.5 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors font-medium"
              >
                <Edit className="h-4 w-4 mr-2" />
                Редактировать
              </button>
            </div>
          )}

          {isOwner && submission.can_resubmit && submission.status !== 'draft' && (
            <div className="mt-6 pt-6 border-t border-gray-200">
              {editing ? (
                <div className="flex flex-wrap gap-3">
                  <button
                    onClick={() => {
                      setEditing(false);
                      setEditContent(submission.content || '');
                      setEditFile(null);
                    }}
                    disabled={saving || submitting}
                    className="flex items-center justify-center px-6 py-2.5 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 disabled:opacity-50 disabled:cursor-not-allowed transition-colors font-medium"
                  >
                    Отмена
                  </button>
                  <button
                    onClick={() => handleSave(true)}
                    disabled={saving || submitting}
                    className="flex items-center justify-center px-6 py-2.5 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors font-medium ml-auto"
                  >
                    <Upload className="h-4 w-4 mr-2" />
                    {submitting ? 'Отправка...' : 'Отправить на проверку'}
                  </button>
                </div>
              ) : (
                <button
                  onClick={handleResubmit}
                  className="flex items-center justify-center w-full px-6 py-2.5 bg-orange-600 text-white rounded-lg hover:bg-orange-700 transition-colors font-medium"
                >
                  <Edit className="h-4 w-4 mr-2" />
                  Пересдать задание
                </button>
              )}
            </div>
          )}

          {canReview && (submission.status === 'submitted' || submission.status === 'under_review') && (
            <form onSubmit={handleReview} className="mt-6 p-6 bg-gray-50 rounded-lg">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Проверка задания</h3>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Статус</label>
                  <select
                    value={reviewData.status}
                    onChange={(e) => setReviewData({ ...reviewData, status: e.target.value })}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500"
                  >
                    <option value="approved">Одобрено</option>
                    <option value="rejected">Отклонено</option>
                    <option value="needs_revision">Требует доработки</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Оценка (макс. {assignment?.max_points || 100})
                  </label>
                  <input
                    type="number"
                    min="0"
                    max={assignment?.max_points || 100}
                    value={reviewData.score}
                    onChange={(e) => setReviewData({ ...reviewData, score: e.target.value })}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Комментарий</label>
                  <textarea
                    value={reviewData.feedback}
                    onChange={(e) => setReviewData({ ...reviewData, feedback: e.target.value })}
                    rows={4}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500"
                    placeholder="Оставьте комментарий для студента..."
                  />
                </div>
                <button
                  type="submit"
                  disabled={reviewing}
                  className="w-full px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50"
                >
                  {reviewing ? 'Сохранение...' : 'Сохранить проверку'}
                </button>
              </div>
            </form>
          )}
        </div>
      </div>
    </div>
  );
};

export default SubmissionDetail;

