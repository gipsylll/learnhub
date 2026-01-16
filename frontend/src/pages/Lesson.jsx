import { useEffect, useState } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { Play, CheckCircle, Clock, ChevronLeft, ChevronRight, BookOpen } from 'lucide-react';
import { courseService, enrollmentService, assignmentService, lessonService, progressService, submissionService } from '../services/api';
import { useAuth } from '../contexts/AuthContext';

const Lesson = () => {
  const { courseId, lessonId } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [lesson, setLesson] = useState(null);
  const [course, setCourse] = useState(null);
  const [enrollment, setEnrollment] = useState(null);
  const [progress, setProgress] = useState(null);
  const [lessonProgress, setLessonProgress] = useState(null);
  const [assignmentsCount, setAssignmentsCount] = useState(0);
  const [requiredAssignments, setRequiredAssignments] = useState([]);
  const [assignmentsSubmissions, setAssignmentsSubmissions] = useState({});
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

        // Загружаем задания для урока и проверяем обязательные
        try {
          const assignmentsResponse = await assignmentService.getAssignments({ lesson: lessonId });
          const assignmentsData = assignmentsResponse.data.results || assignmentsResponse.data || [];
          setAssignmentsCount(assignmentsData.length);
          
          // Фильтруем обязательные задания
          const required = assignmentsData.filter(a => a.is_required);
          setRequiredAssignments(required);
          
          // Загружаем submissions для обязательных заданий
          if (user && required.length > 0) {
            const submissionsData = {};
            for (const assignment of required) {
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
            setAssignmentsSubmissions(submissionsData);
          }
        } catch (error) {
          console.error('Ошибка загрузки заданий:', error);
          setAssignmentsCount(0);
          setRequiredAssignments([]);
        }
      } catch (error) {
        console.error('Ошибка загрузки данных:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [courseId, lessonId, user]);

  const handleProgressUpdate = async () => {
    if (!enrollment) {
      alert('Вы не записаны на этот курс');
      return;
    }

    // Определяем новый процент: если урок завершен (100%), то устанавливаем 0%, иначе 100%
    // Если lessonProgress еще не загружен, предполагаем что урок не завершен
    const isCompleted = lessonProgress && (lessonProgress.progress_percentage === 100 || lessonProgress.status === 'completed');
    
    // Если пытаемся завершить урок, проверяем обязательные задания
    if (!isCompleted && requiredAssignments.length > 0) {
      // Проверяем, что все обязательные задания выполнены (отправлены, не draft)
      const incompleteAssignments = requiredAssignments.filter(assignment => {
        const submission = assignmentsSubmissions[assignment.id];
        // Задание не выполнено, если:
        // 1. Нет submission
        // 2. Submission в статусе draft
        return !submission || submission.status === 'draft';
      });
      
      if (incompleteAssignments.length > 0) {
        const incompleteTitles = incompleteAssignments.map(a => a.title).join(', ');
        alert(`Нельзя завершить урок, пока не выполнены все обязательные задания:\n${incompleteTitles}\n\nПожалуйста, отправьте ответы на задания и повторите попытку.`);
        return;
      }
    }
    
    const newPercentage = isCompleted ? 0 : 100;

    setUpdating(true);
    try {
      const response = await progressService.updateProgress(enrollment.id, lessonId, {
        progress_percentage: newPercentage,
      });
      
      // Сохраняем прогресс урока
      setLessonProgress(response.data);
      
      // Обновляем прогресс курса
      const progressResponse = await progressService.getProgress(enrollment.id);
      setProgress(progressResponse.data);
      
      if (isCompleted) {
        alert('Завершение урока отменено');
      } else {
        alert('Урок отмечен как завершенный!');
      }
    } catch (error) {
      console.error('Ошибка обновления прогресса:', error);
      alert(error.response?.data?.detail || 'Ошибка обновления прогресса');
    } finally {
      setUpdating(false);
    }
  };

  // Обновляем прогресс урока после обновления
  useEffect(() => {
    // Прогресс урока обновляется после handleProgressUpdate
    // При первой загрузке проверяем через общий прогресс или сохраняем после первого обновления
  }, [enrollment, lessonId]);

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
            <div className="flex items-center space-x-4">
              <Link
                to="/courses"
                className="flex items-center text-gray-600 hover:text-indigo-600"
              >
                <ChevronLeft className="h-5 w-5 mr-1" />
                Назад к курсам
              </Link>
              <Link
                to={`/courses/${courseId}`}
                className="flex items-center text-gray-600 hover:text-indigo-600"
              >
                <ChevronLeft className="h-5 w-5 mr-1" />
                Назад к курсу
              </Link>
            </div>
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
          <div className="lg:col-span-3 space-y-8">
            {/* Секция урока */}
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

              {enrollment && (
                <div className="mt-8 pt-8 border-t">
                  {lessonProgress?.progress_percentage === 100 || lessonProgress?.status === 'completed' ? (
                    <button
                      onClick={handleProgressUpdate}
                      disabled={updating}
                      className="bg-gray-600 text-white px-6 py-3 rounded-lg hover:bg-gray-700 transition-colors font-medium flex items-center disabled:bg-gray-400"
                    >
                      <CheckCircle className="h-5 w-5 mr-2" />
                      {updating ? 'Сохранение...' : 'Отменить завершение'}
                    </button>
                  ) : (
                    <button
                      onClick={handleProgressUpdate}
                      disabled={updating}
                      className="bg-green-600 text-white px-6 py-3 rounded-lg hover:bg-green-700 transition-colors font-medium flex items-center disabled:bg-gray-400"
                    >
                      <CheckCircle className="h-5 w-5 mr-2" />
                      {updating ? 'Сохранение...' : 'Отметить как завершенный'}
                    </button>
                  )}
                </div>
              )}
            </div>

            {/* Секция заданий */}
            {assignmentsCount > 0 && (
              <div className="bg-white rounded-lg shadow-sm p-8">
                <h2 className="text-2xl font-semibold text-gray-900 mb-4">Задания</h2>
                <p className="text-gray-600 mb-4">
                  Для этого урока доступно {assignmentsCount} {assignmentsCount === 1 ? 'задание' : assignmentsCount < 5 ? 'задания' : 'заданий'}
                </p>
                <Link
                  to={`/courses/${courseId}/lessons/${lessonId}/assignments`}
                  className="inline-flex items-center px-6 py-3 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors font-medium"
                >
                  <BookOpen className="h-5 w-5 mr-2" />
                  Перейти к заданиям
                </Link>
              </div>
            )}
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


