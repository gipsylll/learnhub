import { useEffect, useState } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { Play, CheckCircle, Clock, ChevronLeft, ChevronRight, FileText, Upload } from 'lucide-react';
import { courseService, enrollmentService, assignmentService, lessonService, progressService } from '../services/api';
import { useAuth } from '../contexts/AuthContext';

const Lesson = () => {
  const { courseId, lessonId } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [lesson, setLesson] = useState(null);
  const [course, setCourse] = useState(null);
  const [enrollment, setEnrollment] = useState(null);
  const [progress, setProgress] = useState(null);
  const [assignments, setAssignments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [updating, setUpdating] = useState(false);

  useEffect(() => {
    const fetchData = async () => {
      try {
        // Используем правильные сервисы
        const [lessonResponse, courseResponse] = await Promise.all([
          lessonService.getLesson(lessonId),
          courseService.getCourse(courseId),
        ]);
        
        if (!lessonResponse.data) {
          console.error('Урок не найден в ответе API');
          setLoading(false);
          return;
        }
        
        if (!courseResponse.data) {
          console.error('Курс не найден в ответе API');
          setLoading(false);
          return;
        }
        
        setLesson(lessonResponse.data);
        setCourse(courseResponse.data);

        if (user) {
          try {
            const enrollmentsResponse = await enrollmentService.getEnrollments();
            const userEnrollment = enrollmentsResponse.data.find(
              (e) => e.course_id === courseId
            );
            if (userEnrollment) {
              setEnrollment(userEnrollment);
              const progressResponse = await progressService.getProgress(userEnrollment.id);
              setProgress(progressResponse.data);
            }
          } catch (error) {
            console.error('Ошибка загрузки прогресса:', error);
          }
        }

        // Загружаем задания для урока
        try {
          const assignmentsResponse = await assignmentService.getAssignments({ lesson: lessonId });
          setAssignments(assignmentsResponse.data.results || assignmentsResponse.data || []);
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

  const handleProgressUpdate = async (percentage) => {
    if (!enrollment) {
      alert('Вы не записаны на этот курс');
      return;
    }

    setUpdating(true);
    try {
      await progressService.updateProgress(enrollment.id, lessonId, {
        progress_percentage: percentage,
      });
      // Обновляем прогресс курса
      const progressResponse = await progressService.getProgress(enrollment.id);
      setProgress(progressResponse.data);
      alert('Урок отмечен как завершенный!');
    } catch (error) {
      console.error('Ошибка обновления прогресса:', error);
      alert(error.response?.data?.detail || 'Ошибка обновления прогресса');
    } finally {
      setUpdating(false);
    }
  };

  const getCurrentModule = () => {
    if (!course?.modules) return null;
    return course.modules.find((m) =>
      m.lessons?.some((l) => l.id === lessonId)
    );
  };

  const getCurrentLessonIndex = () => {
    const module = getCurrentModule();
    if (!module?.lessons) return -1;
    return module.lessons.findIndex((l) => l.id === lessonId);
  };

  const getNextLesson = () => {
    const module = getCurrentModule();
    const currentIndex = getCurrentLessonIndex();
    if (currentIndex === -1 || !module?.lessons) return null;

    if (currentIndex < module.lessons.length - 1) {
      return module.lessons[currentIndex + 1];
    }

    const moduleIndex = course.modules.findIndex((m) => m.id === module.id);
    if (moduleIndex < course.modules.length - 1) {
      const nextModule = course.modules[moduleIndex + 1];
      return nextModule.lessons?.[0] || null;
    }

    return null;
  };

  const getPrevLesson = () => {
    const module = getCurrentModule();
    const currentIndex = getCurrentLessonIndex();
    if (currentIndex === -1 || !module?.lessons) return null;

    if (currentIndex > 0) {
      return module.lessons[currentIndex - 1];
    }

    const moduleIndex = course.modules.findIndex((m) => m.id === module.id);
    if (moduleIndex > 0) {
      const prevModule = course.modules[moduleIndex - 1];
      return prevModule.lessons?.[prevModule.lessons.length - 1] || null;
    }

    return null;
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <p className="text-gray-600">Загрузка урока...</p>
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

  const nextLesson = getNextLesson();
  const prevLesson = getPrevLesson();

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="bg-white border-b sticky top-16 z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <Link
              to={`/courses/${courseId}`}
              className="flex items-center text-gray-600 hover:text-indigo-600"
            >
              <ChevronLeft className="h-5 w-5 mr-1" />
              Назад к курсу
            </Link>
            <div className="flex items-center space-x-4">
              {prevLesson && (
                <Link
                  to={`/courses/${courseId}/lessons/${prevLesson.id}`}
                  className="flex items-center text-gray-600 hover:text-indigo-600"
                >
                  <ChevronLeft className="h-5 w-5 mr-1" />
                  Предыдущий
                </Link>
              )}
              {nextLesson && (
                <Link
                  to={`/courses/${courseId}/lessons/${nextLesson.id}`}
                  className="flex items-center text-indigo-600 hover:text-indigo-800"
                >
                  Следующий
                  <ChevronRight className="h-5 w-5 ml-1" />
                </Link>
              )}
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
          <div className="lg:col-span-3">
            <div className="bg-white rounded-lg shadow-sm p-8">
              <h1 className="text-3xl font-bold text-gray-900 mb-4">{lesson.title}</h1>
              
              {lesson.video_url && (
                <div className="mb-8">
                  <div className="aspect-video bg-gray-900 rounded-lg flex items-center justify-center">
                    <a
                      href={lesson.video_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="flex items-center space-x-3 text-white hover:text-indigo-400 transition-colors"
                    >
                      <Play className="h-16 w-16" />
                      <span className="text-xl font-semibold">Смотреть видео</span>
                    </a>
                  </div>
                </div>
              )}

              <div className="prose max-w-none">
                <div
                  dangerouslySetInnerHTML={{ __html: lesson.content || '<p>Контент урока отсутствует</p>' }}
                />
              </div>

              {/* Задания для урока */}
              {assignments.length > 0 && (
                <div className="mt-8 pt-8 border-t">
                  <h2 className="text-xl font-semibold text-gray-900 mb-4">Задания</h2>
                  <div className="space-y-4">
                    {assignments.map((assignment) => (
                      <div
                        key={assignment.id}
                        className="p-4 bg-gray-50 rounded-lg border border-gray-200"
                      >
                        <div className="flex items-start justify-between mb-2">
                          <div className="flex-1">
                            <h3 className="font-semibold text-gray-900">{assignment.title}</h3>
                            {assignment.description && (
                              <p className="text-sm text-gray-600 mt-1">{assignment.description}</p>
                            )}
                            <div className="flex items-center gap-4 mt-2 text-sm text-gray-500">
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
                        <Link
                          to={`/assignments/${assignment.id}/submit`}
                          className="inline-flex items-center mt-3 px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700"
                        >
                          <Upload className="h-4 w-4 mr-2" />
                          Отправить задание
                        </Link>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {enrollment && (
                <div className="mt-8 pt-8 border-t">
                  <button
                    onClick={() => handleProgressUpdate(100)}
                    disabled={updating}
                    className="bg-green-600 text-white px-6 py-3 rounded-lg hover:bg-green-700 transition-colors font-medium flex items-center disabled:bg-gray-400"
                  >
                    <CheckCircle className="h-5 w-5 mr-2" />
                    {updating ? 'Сохранение...' : 'Отметить как завершенный'}
                  </button>
                </div>
              )}
            </div>
          </div>

          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow-sm p-6 sticky top-24">
              <h3 className="font-semibold text-gray-900 mb-4">Прогресс курса</h3>
              {progress && (
                <div className="space-y-4">
                  <div>
                    <div className="flex justify-between text-sm mb-2">
                      <span className="text-gray-600">Завершено</span>
                      <span className="font-semibold">
                        {progress.completed} / {progress.total}
                      </span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-indigo-600 h-2 rounded-full transition-all"
                        style={{
                          width: `${(progress.completed / progress.total) * 100}%`,
                        }}
                      />
                    </div>
                  </div>
                  <div className="text-sm text-gray-600">
                    <div className="flex items-center mb-2">
                      <Clock className="h-4 w-4 mr-2" />
                      {lesson.duration_minutes || 0} минут
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Lesson;


