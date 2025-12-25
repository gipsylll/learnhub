import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Upload, FileText, ArrowLeft, Save } from 'lucide-react';
import { submissionService, assignmentService } from '../services/api';

const SubmitAssignment = () => {
  const { assignmentId } = useParams();
  const navigate = useNavigate();
  const [assignment, setAssignment] = useState(null);
  const [submission, setSubmission] = useState(null);
  const [content, setContent] = useState('');
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const assignmentResponse = await assignmentService.getAssignment(assignmentId);
        setAssignment(assignmentResponse.data);

        // Проверяем, есть ли уже submission
        try {
          const submissionsResponse = await submissionService.getSubmissions({
            assignment: assignmentId,
          });
          if (submissionsResponse.data.length > 0) {
            const existing = submissionsResponse.data[0];
            setSubmission(existing);
            setContent(existing.content || '');
          }
        } catch (error) {
          // Submission не найден, это нормально
        }
      } catch (error) {
        console.error('Ошибка загрузки данных:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [assignmentId]);

  const handleSave = async (shouldSubmit = false) => {
    // Для отправки на проверку требуется content или file, для черновика не обязательно
    if (shouldSubmit && !content && !file) {
      alert('Необходимо указать либо текстовый ответ, либо загрузить файл');
      return;
    }

    const isSubmitting = shouldSubmit;
    if (isSubmitting) {
      setSubmitting(true);
    } else {
      setSaving(true);
    }

    try {
      const submissionData = {
        assignment: assignmentId,
      };
      if (content !== undefined) submissionData.content = content;
      if (file) submissionData.file = file;

      if (submission) {
        // Для обновления не передаем assignment, только content и file
        const updateData = {};
        if (content !== undefined) updateData.content = content;
        // Передаем file только если выбран новый файл
        if (file) {
          updateData.file = file;
        }
        await submissionService.updateSubmission(submission.id, updateData);
        if (isSubmitting) {
          await submissionService.submitSubmission(submission.id);
        }
      } else {
        const response = await submissionService.createSubmission(submissionData);
        if (isSubmitting) {
          await submissionService.submitSubmission(response.data.id);
        }
      }

      navigate('/submissions');
    } catch (error) {
      alert(error.response?.data?.detail || 'Ошибка сохранения задания');
    } finally {
      setSaving(false);
      setSubmitting(false);
    }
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
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        <button
          onClick={() => navigate(-1)}
          className="inline-flex items-center text-indigo-600 hover:text-indigo-700 mb-6"
        >
          <ArrowLeft className="h-5 w-5 mr-2" />
          Назад
        </button>

        <div className="bg-white rounded-lg shadow-sm p-6">
          <h1 className="text-2xl font-bold text-gray-900 mb-2">{assignment?.title}</h1>
          {assignment?.description && (
            <p className="text-gray-600 mb-6">{assignment.description}</p>
          )}

          {assignment?.due_at && (
            <div className="mb-6 p-4 bg-yellow-50 rounded-lg">
              <p className="text-sm text-gray-700">
                <strong>Дедлайн:</strong>{' '}
                {new Date(assignment.due_at).toLocaleString('ru-RU')}
              </p>
            </div>
          )}

          <div className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Текстовый ответ
              </label>
              <textarea
                value={content}
                onChange={(e) => setContent(e.target.value)}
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
                    onChange={(e) => setFile(e.target.files[0])}
                    className="hidden"
                  />
                </label>
                {file && (
                  <span className="text-gray-700 flex items-center">
                    <FileText className="h-5 w-5 mr-2" />
                    {file.name}
                  </span>
                )}
              </div>
            </div>

            <div className="flex gap-4 pt-4 border-t">
              <button
                onClick={() => handleSave(false)}
                disabled={saving || submitting}
                className="flex-1 flex items-center justify-center px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 disabled:opacity-50"
              >
                <Save className="h-5 w-5 mr-2" />
                {saving ? 'Сохранение...' : 'Сохранить черновик'}
              </button>
              <button
                onClick={() => handleSave(true)}
                disabled={saving || submitting}
                className="flex-1 flex items-center justify-center px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50"
              >
                <Upload className="h-5 w-5 mr-2" />
                {submitting ? 'Отправка...' : 'Отправить на проверку'}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SubmitAssignment;

