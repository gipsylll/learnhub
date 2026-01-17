import { useEffect, useState } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { BookOpen, Clock, User, Star, Play, CheckCircle, Lock, ChevronRight, MessageSquare, Send, Trash2, Edit2, ChevronLeft, Plus } from 'lucide-react';
import { moduleService } from '../services/api';
import { courseService, enrollmentService, reviewService } from '../services/api';
import { useAuth } from '../contexts/AuthContext';

const CourseDetail = () => {
  const { courseId } = useParams();
  const id = courseId;
  const navigate = useNavigate();
  const { user } = useAuth();
  const [course, setCourse] = useState(null);
  const [enrollment, setEnrollment] = useState(null);
  const [loading, setLoading] = useState(true);
  const [enrolling, setEnrolling] = useState(false);
  const [reviews, setReviews] = useState([]);
  const [loadingReviews, setLoadingReviews] = useState(false);
  const [showReviewForm, setShowReviewForm] = useState(false);
  const [reviewForm, setReviewForm] = useState({ rating: 5, comment: '' });
  const [submittingReview, setSubmittingReview] = useState(false);
  const [userReview, setUserReview] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchCourse = async () => {
      setError(null);
      setLoading(true);
      try {
        const response = await courseService.getCourse(id);
        setCourse(response.data);
        
        if (user) {
          try {
            const enrollmentsResponse = await enrollmentService.getEnrollments();
            const userEnrollment = enrollmentsResponse.data.find(
              (e) => e.course_id === id
            );
            setEnrollment(userEnrollment);
          } catch (error) {
            console.error('Ошибка загрузки записи:', error);
          }
        }
      } catch (error) {
        console.error('Ошибка загрузки курса:', error);
        let errorMessage = 'Курс не найден';
        if (error.response?.data?.detail) {
          errorMessage = error.response.data.detail;
        } else if (error.response?.status === 404) {
          errorMessage = 'Курс не найден';
        } else if (error.message) {
          errorMessage = error.message;
        }
        setError(errorMessage);
      } finally {
        setLoading(false);
      }
    };
    fetchCourse();
    
    const fetchReviews = async () => {
      setLoadingReviews(true);
      try {
        const response = await reviewService.getReviews({ course: id });
        const reviewsData = response.data;
        setReviews(reviewsData);
        if (user) {
          const myReview = reviewsData.find(r => {
            const reviewUserId = typeof r.user === 'string' ? r.user : r.user?.id;
            const currentUserId = typeof user.id === 'string' ? user.id : user.id;
            return reviewUserId === currentUserId || reviewUserId === user.id;
          });
          if (myReview) {
            setUserReview(myReview);
            setReviewForm({ rating: myReview.rating, comment: myReview.comment || '' });
          }
        }
      } catch (error) {
        console.error('Ошибка загрузки отзывов:', error);
      } finally {
        setLoadingReviews(false);
      }
    };
    fetchReviews();
  }, [id, user]);

  const handleEnroll = async () => {
    if (!user) {
      navigate('/login');
      return;
    }

    setEnrolling(true);
    try {
      const response = await enrollmentService.createEnrollment(id);
      setEnrollment(response.data);
      navigate(`/my-courses/${response.data.id}`);
    } catch (error) {
      // Если ошибка 401 (неавторизован) - редирект на вход
      if (error.response?.status === 401 || error.response?.status === 403) {
        navigate('/login');
        return;
      }
      alert(error.response?.data?.detail || 'Ошибка записи на курс');
    } finally {
      setEnrolling(false);
    }
  };

  const handleSubmitReview = async () => {
    if (!user) {
      navigate('/login');
      return;
    }

    setSubmittingReview(true);
    try {
      if (userReview) {
        await reviewService.updateReview(userReview.id, reviewForm);
      } else {
        await reviewService.createReview({ course: id, ...reviewForm });
      }
      const response = await reviewService.getReviews({ course: id });
      const reviewsData = response.data;
      setReviews(reviewsData);
      const myReview = reviewsData.find(r => {
        const reviewUserId = typeof r.user === 'string' ? r.user : r.user?.id;
        const currentUserId = typeof user.id === 'string' ? user.id : user.id;
        return reviewUserId === currentUserId || reviewUserId === user.id;
      });
      if (myReview) {
        setUserReview(myReview);
      }
      setShowReviewForm(false);
    } catch (error) {
      alert(error.response?.data?.detail || 'Ошибка сохранения отзыва');
    } finally {
      setSubmittingReview(false);
    }
  };

  const handleDeleteReview = async (reviewId) => {
    if (!confirm('Вы уверены, что хотите удалить отзыв?')) return;
    
    try {
      await reviewService.deleteReview(reviewId);
      setReviews(reviews.filter(r => r.id !== reviewId));
      setUserReview(null);
      setReviewForm({ rating: 5, comment: '' });
      setShowReviewForm(false);
    } catch (error) {
      alert(error.response?.data?.detail || 'Ошибка удаления отзыва');
    }
  };

  // Используем рейтинг из API, если он есть, иначе рассчитываем из отзывов
  const averageRating = course?.rating 
    ? parseFloat(course.rating).toFixed(1)
    : reviews.length > 0
    ? (reviews.reduce((sum, r) => sum + r.rating, 0) / reviews.length).toFixed(1)
    : '0.0';
  
  const reviewsCount = course?.reviews_count !== undefined 
    ? course.reviews_count 
    : reviews.length;

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <p className="text-gray-600">Загрузка курса...</p>
      </div>
    );
  }

  if (error || !course) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <p className="text-gray-600 mb-4">{error || 'Курс не найден'}</p>
          <Link
            to="/courses"
            className="inline-flex items-center px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors"
          >
            <ChevronLeft className="h-5 w-5 mr-1" />
            Вернуться к курсам
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <Link
          to="/courses"
          className="inline-flex items-center text-gray-600 hover:text-indigo-600 mb-4"
        >
          <ChevronLeft className="h-5 w-5 mr-1" />
          Назад к курсам
        </Link>
        
        <div className="bg-white rounded-lg shadow-sm p-8 mb-8">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            <div className="lg:col-span-2">
              <h1 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">{course.title}</h1>
              <p className="text-gray-600 mb-6">{course.description}</p>
              
              <div className="flex items-center space-x-6 mb-6">
                <div className="flex items-center text-gray-600">
                  <User className="h-5 w-5 mr-2" />
                  <span>{course.instructor?.username || 'Инструктор'}</span>
                </div>
                <div className="flex items-center text-gray-600">
                  <BookOpen className="h-5 w-5 mr-2" />
                  <span>{course.modules?.length || 0} модулей</span>
                </div>
                <div className="flex items-center text-yellow-500">
                  <Star className="h-5 w-5 fill-current" />
                  <span className="ml-1 text-gray-600">{averageRating || '—'}</span>
                  <span className="ml-2 text-gray-500">({reviewsCount} {reviewsCount === 1 ? 'отзыв' : reviewsCount < 5 && reviewsCount > 1 ? 'отзыва' : 'отзывов'})</span>
                </div>
              </div>

              {course.prerequisites && course.prerequisites.length > 0 && (
                <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-6">
                  <h3 className="font-semibold text-yellow-900 mb-2">Требования:</h3>
                  <ul className="list-disc list-inside text-yellow-800">
                    {course.prerequisites.map((prereq) => (
                      <li key={prereq.id}>{prereq.required_course_title}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>

            <div className="lg:col-span-1">
              <div className="bg-indigo-50 rounded-lg p-6 sticky top-4">
                <div className="mb-6">
                  <div className="w-full h-48 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-lg flex items-center justify-center mb-4">
                    <BookOpen className="h-16 w-16 text-white opacity-50" />
                  </div>
                  <div className="text-center">
                    <p className="text-2xl font-bold text-gray-900 mb-2">Бесплатно</p>
                    <p className="text-gray-600">Начните обучение прямо сейчас</p>
                  </div>
                </div>
                {enrollment ? (
                  <Link
                    to={`/my-courses/${enrollment.id}`}
                    className="w-full bg-green-600 text-white py-3 rounded-lg hover:bg-green-700 transition-colors font-medium flex items-center justify-center"
                  >
                    <CheckCircle className="h-5 w-5 mr-2" />
                    Перейти к курсу
                  </Link>
                ) : (
                  <button
                    onClick={handleEnroll}
                    disabled={enrolling || !course.is_published}
                    className="w-full bg-indigo-600 text-white py-3 rounded-lg hover:bg-indigo-700 transition-colors font-medium disabled:bg-gray-400 disabled:cursor-not-allowed"
                  >
                    {enrolling ? 'Запись...' : 'Записаться на курс'}
                  </button>
                )}
              </div>
            </div>
          </div>
        </div>

        {course.modules && course.modules.length > 0 && (
          <div className="bg-white rounded-lg shadow-sm p-8">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold text-gray-900">Программа курса</h2>
              {(user?.role === 'instructor' || user?.role === 'admin') && course.instructor?.id === user?.id && (
                <Link
                  to={`/courses/${id}/modules/create`}
                  className="inline-flex items-center px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors font-medium"
                >
                  <Plus className="h-5 w-5 mr-2" />
                  Создать модуль
                </Link>
              )}
            </div>
            <div className="space-y-4">
              {course.modules.map((module, moduleIndex) => (
                <div key={module.id} className="border border-gray-200 rounded-lg overflow-hidden">
                  <div className="bg-gray-50 px-6 py-4 flex items-center justify-between">
                    <div>
                      <h3 className="font-semibold text-gray-900">
                        Модуль {module.order_number}: {module.title}
                      </h3>
                      <p className="text-sm text-gray-600 mt-1">{module.description}</p>
                    </div>
                    <div className="flex items-center gap-4">
                      <span className="text-sm text-gray-500">
                        {module.lessons?.length || 0} уроков
                      </span>
                      {(user?.role === 'instructor' || user?.role === 'admin') && course.instructor?.id === user?.id && (
                        <Link
                          to={`/courses/${id}/modules/${module.id}/lessons/create`}
                          className="inline-flex items-center px-3 py-1 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors text-sm font-medium"
                        >
                          <Plus className="h-4 w-4 mr-1" />
                          Добавить урок
                        </Link>
                      )}
                    </div>
                  </div>
                  {module.lessons && module.lessons.length > 0 && (
                    <div className="px-6 py-4">
                      {module.lessons.map((lesson, lessonIndex) => (
                        <div
                          key={lesson.id}
                          className="flex items-center justify-between py-3 border-b border-gray-100 last:border-0"
                        >
                          <div className="flex items-center space-x-3">
                            <div className="flex-shrink-0 w-8 h-8 rounded-full bg-indigo-100 flex items-center justify-center text-indigo-600 font-medium text-sm">
                              {lessonIndex + 1}
                            </div>
                            <div>
                              <p className="font-medium text-gray-900">{lesson.title}</p>
                              <div className="flex items-center space-x-4 text-sm text-gray-500 mt-1">
                                {lesson.duration_minutes > 0 && (
                                  <span className="flex items-center">
                                    <Clock className="h-4 w-4 mr-1" />
                                    {lesson.duration_minutes} мин
                                  </span>
                                )}
                                {lesson.is_mandatory && (
                                  <span className="text-indigo-600">Обязательный</span>
                                )}
                              </div>
                            </div>
                          </div>
                          {enrollment ? (
                            <Link
                              to={`/courses/${id}/lessons/${lesson.id}`}
                              className="text-indigo-600 hover:text-indigo-800"
                            >
                              <ChevronRight className="h-5 w-5" />
                            </Link>
                          ) : (
                            <Lock className="h-5 w-5 text-gray-400" />
                          )}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Секция отзывов */}
        <div className="bg-white rounded-lg shadow-sm p-8 mt-8">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-2xl font-bold text-gray-900 flex items-center">
              <MessageSquare className="h-6 w-6 mr-2" />
              Отзывы ({reviewsCount})
            </h2>
            {user && !userReview && (
              <button
                onClick={() => setShowReviewForm(!showReviewForm)}
                className="bg-indigo-600 text-white px-4 py-2 rounded-lg hover:bg-indigo-700 transition-colors font-medium flex items-center"
              >
                <MessageSquare className="h-5 w-5 mr-2" />
                Оставить отзыв
              </button>
            )}
          </div>

          {/* Форма отзыва */}
          {(showReviewForm || userReview) && user && (
            <div className="bg-gray-50 rounded-lg p-6 mb-6">
              <h3 className="font-semibold text-gray-900 mb-4">
                {userReview ? 'Редактировать отзыв' : 'Оставить отзыв'}
              </h3>
              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">Оценка</label>
                <div className="flex space-x-1">
                  {[1, 2, 3, 4, 5].map((star) => (
                    <button
                      key={star}
                      type="button"
                      onClick={() => setReviewForm({ ...reviewForm, rating: star })}
                      className={`${reviewForm.rating >= star ? 'text-yellow-400' : 'text-gray-300'}`}
                    >
                      <Star className="h-6 w-6 fill-current" />
                    </button>
                  ))}
                </div>
              </div>
              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">Комментарий</label>
                <textarea
                  value={reviewForm.comment}
                  onChange={(e) => setReviewForm({ ...reviewForm, comment: e.target.value })}
                  rows={4}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500"
                  placeholder="Ваш отзыв о курсе..."
                />
              </div>
              <div className="flex gap-4">
                <button
                  onClick={handleSubmitReview}
                  disabled={submittingReview}
                  className="bg-indigo-600 text-white px-6 py-2 rounded-lg hover:bg-indigo-700 transition-colors font-medium disabled:opacity-50 flex items-center"
                >
                  <Send className="h-5 w-5 mr-2" />
                  {submittingReview ? 'Сохранение...' : 'Отправить'}
                </button>
                {userReview && (
                  <button
                    onClick={() => handleDeleteReview(userReview.id)}
                    className="bg-red-600 text-white px-6 py-2 rounded-lg hover:bg-red-700 transition-colors font-medium flex items-center"
                  >
                    <Trash2 className="h-5 w-5 mr-2" />
                    Удалить
                  </button>
                )}
                {showReviewForm && !userReview && (
                  <button
                    onClick={() => setShowReviewForm(false)}
                    className="bg-gray-600 text-white px-6 py-2 rounded-lg hover:bg-gray-700 transition-colors font-medium"
                  >
                    Отмена
                  </button>
                )}
              </div>
            </div>
          )}

          {/* Список отзывов */}
          {loadingReviews ? (
            <p className="text-gray-600">Загрузка отзывов...</p>
          ) : reviews.length === 0 ? (
            <p className="text-gray-600">Пока нет отзывов. Будьте первым!</p>
          ) : (
            <div className="space-y-6">
              {reviews.map((review) => (
                <div key={review.id} className="border-b border-gray-200 pb-6 last:border-0">
                  <div className="flex items-start space-x-4">
                    <div className="flex-shrink-0">
                      {review.user_avatar_url ? (
                        <img
                          src={review.user_avatar_url}
                          alt={review.user_username}
                          className="h-10 w-10 rounded-full"
                        />
                      ) : (
                        <div className="h-10 w-10 rounded-full bg-indigo-100 flex items-center justify-center">
                          <User className="h-6 w-6 text-indigo-600" />
                        </div>
                      )}
                    </div>
                    <div className="flex-grow">
                      <div className="flex items-center justify-between mb-2">
                        <div>
                          <h4 className="font-semibold text-gray-900">{review.user_username || 'Пользователь'}</h4>
                          <p className="text-sm text-gray-500">
                            {new Date(review.created_at).toLocaleDateString('ru-RU')}
                          </p>
                        </div>
                        <div className="flex items-center">
                          {[1, 2, 3, 4, 5].map((star) => (
                            <Star
                              key={star}
                              className={`h-5 w-5 ${
                                star <= review.rating ? 'text-yellow-400 fill-current' : 'text-gray-300'
                              }`}
                            />
                          ))}
                        </div>
                      </div>
                      {review.comment && (
                        <p className="text-gray-700 mt-2">{review.comment}</p>
                      )}
                      {user && (() => {
                        const reviewUserId = typeof review.user === 'string' ? review.user : review.user?.id;
                        const currentUserId = typeof user.id === 'string' ? user.id : user.id;
                        return reviewUserId === currentUserId || reviewUserId === user.id;
                      })() && (
                        <div className="mt-4 flex gap-2">
                          <button
                            onClick={() => {
                              setUserReview(review);
                              setReviewForm({ rating: review.rating, comment: review.comment || '' });
                              setShowReviewForm(true);
                            }}
                            className="text-indigo-600 hover:text-indigo-800 text-sm flex items-center"
                          >
                            <Edit2 className="h-4 w-4 mr-1" />
                            Редактировать
                          </button>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default CourseDetail;


