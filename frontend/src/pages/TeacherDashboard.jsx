import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Plus, BookOpen, FolderOpen, FileText, ChevronRight, Globe } from 'lucide-react';
import { courseService } from '../services/api';
import { useAuth } from '../contexts/AuthContext';

const TeacherDashboard = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [courses, setCourses] = useState([]);
  const [coursesWithModules, setCoursesWithModules] = useState([]);
  const [loading, setLoading] = useState(true);
  const [loadingModules, setLoadingModules] = useState(false);
  const [publishingCourseId, setPublishingCourseId] = useState(null);
  const [activeTab, setActiveTab] = useState('courses'); // courses, modules, lessons

  console.log('TeacherDashboard rendered, user:', user);

  useEffect(() => {
    const fetchCourses = async () => {
      try {
        // Для инструкторов и админов загружаем их курсы через параметр instructor
        const params = { published_only: false };
        
        // Фильтруем по ID текущего пользователя
        if (user?.id) {
          params.instructor = user.id;
        }
        
        const response = await courseService.getCourses(params);
        const coursesData = response.data.results || response.data || [];
        
        // Дополнительная проверка на клиенте с нормализацией ID (приводим к строкам для сравнения)
        const myCourses = coursesData.filter(course => {
          const instructorId = course.instructor_id || (course.instructor?.id || course.instructor);
          const userId = user?.id;
          // Сравниваем как строки, чтобы избежать проблем с типами UUID vs string
          return String(instructorId) === String(userId);
        });
        
        console.log('Загружено курсов:', coursesData.length, 'Отфильтровано:', myCourses.length);
        console.log('User ID:', user?.id, 'User role:', user?.role);
        console.log('Courses:', coursesData.map(c => ({ id: c.id, title: c.title, instructor_id: c.instructor_id })));
        
        setCourses(myCourses);
      } catch (error) {
        console.error('Ошибка загрузки курсов:', error);
        setCourses([]);
      } finally {
        setLoading(false);
      }
    };

    if (user && (user.role === 'instructor' || user.role === 'admin')) {
      fetchCourses();
    }
  }, [user]);

  // Загружаем курсы с модулями при переключении на вкладку lessons
  useEffect(() => {
    const fetchCoursesWithModules = async () => {
      if (activeTab !== 'lessons' || courses.length === 0) {
        return;
      }

      setLoadingModules(true);
      try {
        // Загружаем детальную информацию о каждом курсе с модулями
        const coursesData = await Promise.all(
          courses.map(async (course) => {
            try {
              const response = await courseService.getCourse(course.id);
              return response.data;
            } catch (error) {
              console.error(`Ошибка загрузки курса ${course.id}:`, error);
              return course; // Возвращаем исходный курс, если детали не загрузились
            }
          })
        );
        setCoursesWithModules(coursesData);
      } catch (error) {
        console.error('Ошибка загрузки курсов с модулями:', error);
      } finally {
        setLoadingModules(false);
      }
    };

    fetchCoursesWithModules();
  }, [activeTab, courses]);

  const handlePublishCourse = async (courseId) => {
    setPublishingCourseId(courseId);
    try {
      await courseService.publishCourse(courseId);
      // Обновляем список курсов после публикации
      const params = { published_only: false };
      if (user?.id) {
        params.instructor = user.id;
      }
      const response = await courseService.getCourses(params);
      const coursesData = response.data.results || response.data || [];
      const myCourses = coursesData.filter(course => {
        const instructorId = course.instructor_id || (course.instructor?.id || course.instructor);
        const userId = user?.id;
        return String(instructorId) === String(userId);
      });
      setCourses(myCourses);
    } catch (error) {
      console.error('Ошибка публикации курса:', error);
      let errorMessage = 'Ошибка при публикации курса';
      if (error.response?.data?.detail) {
        errorMessage = error.response.data.detail;
      } else if (error.response?.data?.message) {
        errorMessage = error.response.data.message;
      }
      alert(errorMessage);
    } finally {
      setPublishingCourseId(null);
    }
  };

  if (!user || (user.role !== 'instructor' && user.role !== 'admin')) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="bg-white rounded-lg shadow-sm p-8 text-center">
          <p className="text-gray-600">У вас нет прав для доступа к этой странице</p>
        </div>
      </div>
    );
  }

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
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Управление курсами</h1>
          <p className="text-gray-600">Создавайте и управляйте своими курсами, модулями и уроками</p>
        </div>

        {/* Кнопки создания */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
          <button
            onClick={() => navigate('/courses/create')}
            className="flex flex-col items-center justify-center p-6 bg-white rounded-lg shadow-sm hover:shadow-md transition-shadow border-2 border-indigo-200 hover:border-indigo-400"
          >
            <div className="bg-indigo-100 p-3 rounded-lg mb-4">
              <BookOpen className="h-8 w-8 text-indigo-600" />
            </div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Создать курс</h3>
            <p className="text-sm text-gray-600 text-center">Создайте новый курс с нуля</p>
          </button>

          <button
            onClick={() => setActiveTab('modules')}
            className="flex flex-col items-center justify-center p-6 bg-white rounded-lg shadow-sm hover:shadow-md transition-shadow border-2 border-gray-200 hover:border-indigo-400"
          >
            <div className="bg-blue-100 p-3 rounded-lg mb-4">
              <FolderOpen className="h-8 w-8 text-blue-600" />
            </div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Создать модуль</h3>
            <p className="text-sm text-gray-600 text-center">Добавьте новый модуль к существующему курсу</p>
          </button>

          <button
            onClick={() => setActiveTab('lessons')}
            className="flex flex-col items-center justify-center p-6 bg-white rounded-lg shadow-sm hover:shadow-md transition-shadow border-2 border-gray-200 hover:border-indigo-400"
          >
            <div className="bg-green-100 p-3 rounded-lg mb-4">
              <FileText className="h-8 w-8 text-green-600" />
            </div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Создать урок</h3>
            <p className="text-sm text-gray-600 text-center">Добавьте новый урок к модулю курса</p>
          </button>
        </div>

        {/* Вкладки */}
        <div className="mb-6">
          <div className="flex space-x-4 border-b border-gray-200">
            <button
              onClick={() => setActiveTab('courses')}
              className={`px-4 py-2 font-medium ${
                activeTab === 'courses'
                  ? 'text-indigo-600 border-b-2 border-indigo-600'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              Мои курсы ({courses.length})
            </button>
            {activeTab === 'modules' && courses.length > 0 && (
              <button
                onClick={() => setActiveTab('modules')}
                className="px-4 py-2 font-medium text-indigo-600 border-b-2 border-indigo-600"
              >
                Выберите курс для модуля
              </button>
            )}
            {activeTab === 'lessons' && courses.length > 0 && (
              <button
                onClick={() => setActiveTab('lessons')}
                className="px-4 py-2 font-medium text-indigo-600 border-b-2 border-indigo-600"
              >
                Выберите модуль для урока
              </button>
            )}
          </div>
        </div>

        {/* Контент вкладок */}
        {activeTab === 'courses' && (
          <div className="bg-white rounded-lg shadow-sm">
            {courses.length === 0 ? (
              <div className="p-12 text-center">
                <BookOpen className="h-16 w-16 text-gray-400 mx-auto mb-4" />
                <h3 className="text-lg font-semibold text-gray-900 mb-2">У вас пока нет курсов</h3>
                <p className="text-gray-600 mb-6">Создайте свой первый курс, чтобы начать</p>
                <button
                  onClick={() => navigate('/courses/create')}
                  className="inline-flex items-center px-6 py-3 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors font-medium"
                >
                  <Plus className="h-5 w-5 mr-2" />
                  Создать курс
                </button>
              </div>
            ) : (
              <div className="divide-y divide-gray-200">
                {courses.map((course) => (
                  <div key={course.id} className="p-6 hover:bg-gray-50 transition-colors">
                    <div className="flex items-center justify-between">
                      <div className="flex-1">
                        <div className="flex items-center gap-3 mb-2">
                          <h3 className="text-xl font-semibold text-gray-900">{course.title}</h3>
                          {!course.is_published && (
                            <span className="px-2 py-1 bg-yellow-100 text-yellow-800 rounded text-xs font-medium">
                              Черновик
                            </span>
                          )}
                          {course.is_published && (
                            <span className="px-2 py-1 bg-green-100 text-green-800 rounded text-xs font-medium">
                              Опубликован
                            </span>
                          )}
                        </div>
                        <p className="text-gray-600 mb-2">{course.description || 'Описание отсутствует'}</p>
                        <div className="flex items-center gap-4 text-sm text-gray-500">
                          <span>Модулей: {course.modules_count || 0}</span>
                          <span>Уровень: {course.level === 'beginner' ? 'Начальный' : course.level === 'intermediate' ? 'Средний' : 'Продвинутый'}</span>
                          {course.tags && course.tags.length > 0 && (
                            <div className="flex gap-1">
                              {course.tags.slice(0, 3).map((tag, index) => (
                                <span key={index} className="px-2 py-1 bg-gray-100 rounded text-xs">
                                  {tag}
                                </span>
                              ))}
                              {course.tags.length > 3 && <span className="text-xs">+{course.tags.length - 3}</span>}
                            </div>
                          )}
                        </div>
                      </div>
                      <div className="flex items-center gap-3 ml-4">
                        <Link
                          to={`/courses/${course.id}`}
                          className="px-4 py-2 text-indigo-600 hover:text-indigo-700 font-medium"
                        >
                          Просмотр
                        </Link>
                        {!course.is_published && (
                          <button
                            onClick={() => handlePublishCourse(course.id)}
                            disabled={publishingCourseId === course.id}
                            className="flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors font-medium"
                          >
                            <Globe className="h-4 w-4" />
                            {publishingCourseId === course.id ? 'Публикация...' : 'Опубликовать'}
                          </button>
                        )}
                        {course.is_published && (
                          <span className="px-4 py-2 bg-gray-100 text-gray-600 rounded-lg font-medium cursor-default">
                            Опубликован
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {activeTab === 'modules' && (
          <div className="bg-white rounded-lg shadow-sm">
            {courses.length === 0 ? (
              <div className="p-12 text-center">
                <p className="text-gray-600 mb-4">Сначала создайте курс, чтобы добавить к нему модуль</p>
                <button
                  onClick={() => navigate('/courses/create')}
                  className="inline-flex items-center px-6 py-3 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors font-medium"
                >
                  <Plus className="h-5 w-5 mr-2" />
                  Создать курс
                </button>
              </div>
            ) : (
              <div className="p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Выберите курс для создания модуля</h3>
                <div className="space-y-3">
                  {courses.map((course) => (
                    <Link
                      key={course.id}
                      to={`/courses/${course.id}/modules/create`}
                      className="flex items-center justify-between p-4 border border-gray-200 rounded-lg hover:border-indigo-400 hover:bg-indigo-50 transition-colors"
                    >
                      <div>
                        <h4 className="font-medium text-gray-900">{course.title}</h4>
                        <p className="text-sm text-gray-600">Модулей: {course.modules_count || 0}</p>
                      </div>
                      <ChevronRight className="h-5 w-5 text-gray-400" />
                    </Link>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === 'lessons' && (
          <div className="bg-white rounded-lg shadow-sm">
            {loadingModules ? (
              <div className="p-12 text-center">
                <p className="text-gray-600">Загрузка модулей...</p>
              </div>
            ) : courses.length === 0 ? (
              <div className="p-12 text-center">
                <p className="text-gray-600 mb-4">Сначала создайте курс с модулем, чтобы добавить урок</p>
                <button
                  onClick={() => navigate('/courses/create')}
                  className="inline-flex items-center px-6 py-3 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors font-medium"
                >
                  <Plus className="h-5 w-5 mr-2" />
                  Создать курс
                </button>
              </div>
            ) : (
              <div className="p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Выберите курс, чтобы выбрать модуль для урока</h3>
                <div className="space-y-4">
                  {(coursesWithModules.length > 0 ? coursesWithModules : courses).map((course) => (
                    <div key={course.id} className="border border-gray-200 rounded-lg p-4">
                      <h4 className="font-medium text-gray-900 mb-3">{course.title}</h4>
                      {course.modules && course.modules.length > 0 ? (
                        <div className="space-y-2">
                          {course.modules.map((module) => (
                            <Link
                              key={module.id}
                              to={`/courses/${course.id}/modules/${module.id}/lessons/create`}
                              className="flex items-center justify-between p-3 bg-gray-50 rounded-lg hover:bg-indigo-50 hover:border-indigo-200 border border-transparent transition-colors"
                            >
                              <div>
                                <span className="font-medium text-gray-900">{module.title}</span>
                                <span className="text-sm text-gray-600 ml-2">({module.lessons_count || module.lessons?.length || 0} уроков)</span>
                              </div>
                              <ChevronRight className="h-5 w-5 text-gray-400" />
                            </Link>
                          ))}
                        </div>
                      ) : (
                        <p className="text-sm text-gray-500">В этом курсе пока нет модулей. Создайте модуль сначала.</p>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default TeacherDashboard;
