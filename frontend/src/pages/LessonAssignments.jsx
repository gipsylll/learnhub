import { useEffect, useState } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { Clock, FileText, Upload, Save, X, ArrowLeft, CheckCircle } from 'lucide-react';
import { assignmentService, submissionService, lessonService, courseService } from '../services/api';
import { useAuth } from '../contexts/AuthContext';

const LessonAssignments = () => {
  const { courseId, lessonId } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [lesson, setLesson] = useState(null);
  const [course, setCourse] = useState(null);
  const [assignments, setAssignments] = useState([]);
  const [submissions, setSubmissions] = useState({});
  const [editingSubmission, setEditingSubmission] = useState(null);
  const [submissionContent, setSubmissionContent] = useState('');
  const [submissionFile, setSubmissionFile] = useState(null);
  const [savingSubmission, setSavingSubmission] = useState(null);
  const [submittingSubmission, setSubmittingSubmission] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [lessonResponse, courseResponse] = await Promise.all([
          lessonService.getLesson(lessonId),
          courseService.getCourse(courseId),
        ]);
        
        setLesson(lessonResponse.data);
        setCourse(courseResponse.data);

        // Загружаем задания для урока
        try {
          const assignmentsResponse = await assignmentService.getAssignments({ lesson: lessonId });
          const assignmentsData = assignmentsResponse.data.results || assignmentsResponse.data || [];
          setAssignments(assignmentsData);

          // Загружаем существующие submissions для каждого задания
          if (user && assignmentsData.length > 0) {
            const submissionsData = {};
            for (const assignment of assignmentsData) {
              try {
                const submissionsResponse = await submissionService.getSubmissions({
                  assignment: assignment.id,
                });
                const userSubmission = submissionsResponse.data.results?.find(
                  (s) => s.user === user.id || s.user?.id === user.id
                ) || submissionsResponse.data.find(
                  (s) => s.user === user.id || s.user?.id === user.id
                );
                if (userSubmission) {
                  submissionsData[assignment.id] = userSubmission;
                }
              } catch (error) {
                console.error(`Ошибка загрузки submission для задания ${assignment.id}:`, error);
              }
            }
            setSubmissions(submissionsData);
          }
        } catch (error) {
          console.error('Ошибка загрузки заданий:', error);
          setAssignments([]);
        }
      } catch (error) {
        console.error('Ошибка загрузки данных:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [courseId, lessonId, user]);

  const handleStartEditSubmission = (assignment) => {
    const submission = submissions[assignment.id];
    setEditingSubmission(assignment.id);
    setSubmissionContent(submission?.content || '');
    setSubmissionFile(null);
  };

  const handleCancelEdit = () => {
    setEditingSubmission(null);
    setSubmissionContent('');
    setSubmissionFile(null);
  };

  const handleSubmitSubmission = async (assignmentId) => {
    const submission = submissions[assignmentId];
    if (!submission || submission.status !== 'draft') {
      alert('Можно отправить только черновик');
      return;
    }
    
    if (!submission.content && !submission.file) {
      alert('Необходимо указать либо текстовый ответ, либо загрузить файл');
      return;
    }

    setSubmittingSubmission(assignmentId);
    try {
      await submissionService.submitSubmission(submission.id);
      
      // Обновляем submission
      const submissionsResponse = await submissionService.getSubmissions({
        assignment: assignmentId,
      });
      const userSubmission = submissionsResponse.data.results?.find(
        (s) => s.user === user.id || s.user?.id === user.id
      ) || submissionsResponse.data.find(
        (s) => s.user === user.id || s.user?.id === user.id
      );
      
      if (!userSubmission) {
        try {
          const detailResponse = await submissionService.getSubmission(submission.id);
          setSubmissions(prev => ({
            ...prev,
            [assignmentId]: detailResponse.data,
          }));
        } catch (error) {
          console.error('Ошибка загрузки submission:', error);
        }
      } else {
        setSubmissions(prev => ({
          ...prev,
          [assignmentId]: userSubmission,
        }));
      }
    } catch (error) {
      alert(error.response?.data?.detail || 'Ошибка отправки ответа');
    } finally {
      setSubmittingSubmission(null);
    }
  };

  const handleSaveSubmission = async (assignmentId, shouldSubmit = false) => {
    if (shouldSubmit && !submissionContent && !submissionFile) {
      alert('Необходимо указать либо текстовый ответ, либо загрузить файл');
      return;
    }

    const submission = submissions[assignmentId];
    if (shouldSubmit) {
      setSubmittingSubmission(assignmentId);
    } else {
      setSavingSubmission(assignmentId);
    }

    try {
      const submissionData = {
        assignment: assignmentId,
      };
      if (submissionContent !== undefined) submissionData.content = submissionContent;
      if (submissionFile) submissionData.file = submissionFile;

      let submissionId;
      if (submission) {
        const updateData = {};
        if (submissionContent !== undefined) updateData.content = submissionContent;
        if (submissionFile) {
          updateData.file = submissionFile;
        }
        const updateResponse = await submissionService.updateSubmission(submission.id, updateData);
        submissionId = submission.id;
        if (shouldSubmit) {
          await submissionService.submitSubmission(submission.id);
        }
      } else {
        const createResponse = await submissionService.createSubmission(submissionData);
        submissionId = createResponse.data.id;
        if (shouldSubmit) {
          await submissionService.submitSubmission(submissionId);
        }
      }

      // Обновляем список submissions - загружаем свежие данные
      const submissionsResponse = await submissionService.getSubmissions({
        assignment: assignmentId,
      });
      const userSubmission = submissionsResponse.data.results?.find(
        (s) => s.user === user.id || s.user?.id === user.id
      ) || submissionsResponse.data.find(
        (s) => s.user === user.id || s.user?.id === user.id
      );
      
      // Если не нашли через список, загружаем по ID
      let finalSubmission = userSubmission;
      if (!finalSubmission && submissionId) {
        try {
          const detailResponse = await submissionService.getSubmission(submissionId);
          finalSubmission = detailResponse.data;
        } catch (error) {
          console.error('Ошибка загрузки submission:', error);
        }
      }
      
      setSubmissions(prev => ({
        ...prev,
        [assignmentId]: finalSubmission || null,
      }));
      setEditingSubmission(null);
      setSubmissionContent('');
      setSubmissionFile(null);
    } catch (error) {
      alert(error.response?.data?.detail || 'Ошибка сохранения ответа');
    } finally {
      setSavingSubmission(null);
      setSubmittingSubmission(null);
    }
  };

  const getStatusBadge = (status) => {
    const statusConfig = {
      draft: { label: 'Черновик', className: 'bg-gray-100 text-gray-800' },
      submitted: { label: 'Отправлено', className: 'bg-blue-100 text-blue-800' },
      under_review: { label: 'На проверке', className: 'bg-yellow-100 text-yellow-800' },
      approved: { label: 'Одобрено', className: 'bg-green-100 text-green-800' },
      rejected: { label: 'Отклонено', className: 'bg-red-100 text-red-800' },
      needs_revision: { label: 'Требует доработки', className: 'bg-orange-100 text-orange-800' },
    };
    const config = statusConfig[status] || statusConfig.draft;
    return (
      <span className={`px-2 py-1 rounded text-xs font-medium ${config.className}`}>
        {config.label}
      </span>
    );
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <p className="text-gray-600">Загрузка заданий...</p>
      </div>
    );
  }

  if (!lesson || !course) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <p className="text-gray-600">Урок не найден</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="bg-white border-b sticky top-16 z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <Link
              to={`/courses/${courseId}/lessons/${lessonId}`}
              className="flex items-center text-gray-600 hover:text-indigo-600"
            >
              <ArrowLeft className="h-5 w-5 mr-1" />
              Назад к уроку
            </Link>
            <Link
              to={`/courses/${courseId}`}
              className="flex items-center text-gray-600 hover:text-indigo-600"
            >
              Назад к курсу
            </Link>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Задания к уроку: {lesson.title}</h1>
          <p className="text-gray-600">Курс: {course.title}</p>
        </div>

        {assignments.length === 0 ? (
          <div className="bg-white rounded-lg shadow-sm p-8 text-center">
            <p className="text-gray-600">Для этого урока пока нет заданий</p>
          </div>
        ) : (
          <div className="space-y-6">
            {assignments.map((assignment) => {
              const submission = submissions[assignment.id];
              const isEditing = editingSubmission === assignment.id;
              
              return (
                <div
                  key={assignment.id}
                  className="bg-white rounded-lg shadow-sm p-8"
                >
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex-1">
                      <h2 className="text-2xl font-semibold text-gray-900 mb-2">{assignment.title}</h2>
                      {assignment.description && (
                        <div className="mt-3 p-3 bg-gray-100 rounded-lg">
                          <p className="text-xs font-medium text-gray-500 mb-1">Описание задания:</p>
                          <p className="text-sm text-gray-700 whitespace-pre-wrap">{assignment.description}</p>
                        </div>
                      )}
                      <div className="flex items-center gap-4 mt-3 text-sm text-gray-500">
                        {assignment.due_at && (
                          <span className="flex items-center">
                            <Clock className="h-4 w-4 mr-1" />
                            Дедлайн: {new Date(assignment.due_at).toLocaleString('ru-RU')}
                          </span>
                        )}
                        <span>Макс. баллов: {assignment.max_points}</span>
                        {assignment.is_required && (
                          <span className="text-indigo-600 font-medium">Обязательное</span>
                        )}
                      </div>
                    </div>
                  </div>

                  {/* Существующий ответ */}
                  {submission && !isEditing && (
                    <div className="mt-6 p-4 bg-gray-50 rounded-lg border border-gray-200">
                      <div className="flex items-center justify-between mb-2">
                        <span className="font-medium text-gray-900">Ваш ответ:</span>
                        {getStatusBadge(submission.status)}
                      </div>
                      {submission.content && (
                        <p className="text-sm text-gray-700 mt-2 whitespace-pre-wrap">{submission.content}</p>
                      )}
                      {submission.file && (
                        <div className="mt-2 flex items-center text-sm text-indigo-600">
                          <FileText className="h-4 w-4 mr-2" />
                          <a href={submission.file} target="_blank" rel="noopener noreferrer" className="hover:underline">
                            Файл: {submission.file.split('/').pop()}
                          </a>
                        </div>
                      )}
                      {submission.score !== null && submission.score !== undefined && (
                        <div className="mt-2 text-sm">
                          <span className="font-medium text-gray-700">Оценка: </span>
                          <span className="text-indigo-600 font-semibold">
                            {submission.score} / {assignment.max_points}
                          </span>
                        </div>
                      )}
                      {submission.feedback && (
                        <div className="mt-3 p-3 bg-blue-50 rounded border border-blue-200">
                          <p className="text-xs font-medium text-blue-900 mb-1">Комментарий преподавателя:</p>
                          <p className="text-sm text-blue-800 whitespace-pre-wrap">{submission.feedback}</p>
                        </div>
                      )}
                      {(submission.status === 'draft' || submission.status === 'needs_revision' || submission.status === 'rejected') && (
                        <div className="mt-3 flex gap-3">
                          <button
                            onClick={() => handleStartEditSubmission(assignment)}
                            className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 text-sm"
                          >
                            Редактировать ответ
                          </button>
                          {submission.status === 'draft' && (submission.content || submission.file) && (
                            <button
                              onClick={() => handleSubmitSubmission(assignment.id)}
                              disabled={submittingSubmission === assignment.id}
                              className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 text-sm flex items-center"
                            >
                              <Upload className="h-4 w-4 mr-2" />
                              {submittingSubmission === assignment.id ? 'Отправка...' : 'Отправить на проверку'}
                            </button>
                          )}
                        </div>
                      )}
                    </div>
                  )}

                  {/* Форма для создания/редактирования ответа */}
                  {(!submission || isEditing) && user && (
                    <div className="mt-6 p-4 bg-gray-50 rounded-lg border border-gray-200">
                      <h3 className="font-medium text-gray-900 mb-3">
                        {submission ? 'Редактировать ответ' : 'Дать ответ на задание'}
                      </h3>
                      <div className="space-y-4">
                        <div>
                          <label className="block text-sm font-medium text-gray-700 mb-2">
                            Текстовый ответ
                          </label>
                          <textarea
                            value={submissionContent}
                            onChange={(e) => setSubmissionContent(e.target.value)}
                            rows={8}
                            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                            placeholder="Введите ваш ответ здесь..."
                          />
                        </div>
                        <div>
                          <label className="block text-sm font-medium text-gray-700 mb-2">
                            Или загрузите файл
                          </label>
                          <div className="flex items-center gap-4">
                            <label className="flex items-center px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 cursor-pointer text-sm">
                              <Upload className="h-4 w-4 mr-2" />
                              Выбрать файл
                              <input
                                type="file"
                                onChange={(e) => setSubmissionFile(e.target.files?.[0] || null)}
                                className="hidden"
                              />
                            </label>
                            {submissionFile && (
                              <span className="text-gray-700 flex items-center text-sm">
                                <FileText className="h-4 w-4 mr-2" />
                                {submissionFile.name}
                              </span>
                            )}
                            {submission?.file && !submissionFile && (
                              <span className="text-gray-500 text-sm">
                                Текущий файл: {submission.file.split('/').pop()}
                              </span>
                            )}
                          </div>
                        </div>
                        <div className="flex gap-3 pt-2">
                          <button
                            onClick={() => handleSaveSubmission(assignment.id, false)}
                            disabled={savingSubmission === assignment.id || submittingSubmission === assignment.id}
                            className="flex-1 flex items-center justify-center px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 disabled:opacity-50 text-sm"
                          >
                            <Save className="h-4 w-4 mr-2" />
                            {savingSubmission === assignment.id ? 'Сохранение...' : 'Сохранить черновик'}
                          </button>
                          <button
                            onClick={() => handleSaveSubmission(assignment.id, true)}
                            disabled={savingSubmission === assignment.id || submittingSubmission === assignment.id}
                            className="flex-1 flex items-center justify-center px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50 text-sm"
                          >
                            <Upload className="h-4 w-4 mr-2" />
                            {submittingSubmission === assignment.id ? 'Отправка...' : 'Отправить на проверку'}
                          </button>
                          {isEditing && (
                            <button
                              onClick={handleCancelEdit}
                              className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 text-sm"
                            >
                              <X className="h-4 w-4" />
                            </button>
                          )}
                        </div>
                      </div>
                    </div>
                  )}

                  {/* Кнопка для создания нового ответа, если нет submission */}
                  {!submission && !isEditing && !user && (
                    <div className="mt-6 p-4 bg-yellow-50 rounded-lg border border-yellow-200">
                      <p className="text-sm text-yellow-800">Войдите, чтобы дать ответ на задание</p>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};

export default LessonAssignments;