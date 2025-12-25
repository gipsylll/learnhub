import { useEffect, useState } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { BookOpen, Clock, CheckCircle, Play, Lock, ChevronRight, Award, MessageSquare, Star, Send, Trash2, Edit2, User } from 'lucide-react';
import { courseService, enrollmentService, certificateService, progressService, reviewService } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import { generateCertificatePdf } from '../utils/certificatePdf';

const EnrolledCourse = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [course, setCourse] = useState(null);
  const [enrollment, setEnrollment] = useState(null);
  const [progress, setProgress] = useState(null);
  const [certificate, setCertificate] = useState(null);
  const [loading, setLoading] = useState(true);
  const [issuing, setIssuing] = useState(false);
  const [reviews, setReviews] = useState([]);
  const [loadingReviews, setLoadingReviews] = useState(false);
  const [showReviewForm, setShowReviewForm] = useState(false);
  const [reviewForm, setReviewForm] = useState({ rating: 5, comment: '' });
  const [submittingReview, setSubmittingReview] = useState(false);
  const [userReview, setUserReview] = useState(null);

  useEffect(() => {
    if (!user) {
      navigate('/login');
      return;
    }

    const fetchData = async () => {
      try {
        const enrollmentResponse = await enrollmentService.getEnrollment(id);
        const enrollmentData = enrollmentResponse.data;
        setEnrollment(enrollmentData);

        const courseResponse = await courseService.getCourse(enrollmentData.course_id);
        setCourse(courseResponse.data);

        const progressResponse = await progressService.getProgress(id);
        setProgress(progressResponse.data);
        
        // Проверяем, есть ли уже сертификат
        try {
          const certificatesResponse = await certificateService.getCertificates();
          const certificates = certificatesResponse.data.results || certificatesResponse.data || [];
          const userCertificate = certificates.find(cert => cert.enrollment === enrollmentData.id);
          if (userCertificate) {
            setCertificate(userCertificate);
          }
        } catch (error) {
          console.error('Ошибка загрузки сертификата:', error);
        }

        // Загружаем отзывы курса
        try {
          const response = await reviewService.getReviews({ course: courseResponse.data.id });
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
        }
      } catch (error) {
        console.error('Ошибка загрузки данных:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [id, user, navigate]);
  
  const handleIssueCertificate = async () => {
    if (!enrollment || !course || !user) return;
    
    setIssuing(true);
    try {
      // Создаем сертификат на бэкенде
      const certificateResponse = await certificateService.issueCertificate(enrollment.id);
      const newCertificate = certificateResponse.data;
      
      // Генерируем PDF на фронтенде
      const studentName = user.profile?.display_name || user.username || 'Студент';
      const pdfBlob = await generateCertificatePdf({
        certificateNumber: newCertificate.certificate_number,
        studentName: studentName,
        courseTitle: course.title,
        finalGrade: enrollment.final_grade || null,
        issuedAt: newCertificate.issued_at,
      });
      
      // Загружаем PDF на бэкенд
      await certificateService.uploadPdf(newCertificate.id, pdfBlob);
      
      // Обновляем сертификат в состоянии
      setCertificate(newCertificate);
      alert('Сертификат успешно выдан!');
    } catch (error) {
      console.error('Ошибка выдачи сертификата:', error);
      alert(error.response?.data?.detail || 'Ошибка выдачи сертификата');
    } finally {
      setIssuing(false);
    }
  };

  const handleSubmitReview = async () => {
    if (!user || !course) {
      navigate('/login');
      return;
    }

    setSubmittingReview(true);
    try {
      const courseId = course.id;
      if (userReview) {
        await reviewService.updateReview(userReview.id, reviewForm);
      } else {
        await reviewService.createReview({ course: courseId, ...reviewForm });
      }
      // Перезагружаем отзывы
      const response = await reviewService.getReviews({ course: courseId });
      const reviewsData = response.data;
      setReviews(reviewsData);
      const myReview = reviewsData.find(r => {
        const reviewUserId = typeof r.user === 'string' ? r.user : r.user?.id;
        const currentUserId = typeof user.id === 'string' ? user.id : user.id;
        return reviewUserId === currentUserId || reviewUserId === user.id;
      });
      if (myReview) {
        setUserReview(myReview);
      } else {
        setUserReview(null);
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

  const averageRating = reviews.length > 0
    ? (reviews.reduce((sum, r) => sum + r.rating, 0) / reviews.length).toFixed(1)
    : '0.0';

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <p className="text-gray-600">Загрузка курса...</p>
      </div>
    );
  }

  if (!course || !enrollment) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <p className="text-gray-600">Курс не найден</p>
      </div>
    );
  }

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

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="bg-white rounded-lg shadow-sm p-8 mb-8">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h1 className="text-3xl md:text-4xl font-bold text-gray-900 mb-2">{course.title}</h1>
              <p className="text-gray-600">{course.description}</p>
            </div>
            {getStatusBadge(enrollment.status)}
          </div>

          {progress && (
            <div className="bg-indigo-50 rounded-lg p-6 mb-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="font-semibold text-gray-900">Прогресс курса</h3>
                <span className="text-2xl font-bold text-indigo-600">
                  {Math.round((progress.completed / progress.total) * 100)}%
                </span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-3">
                <div
                  className="bg-indigo-600 h-3 rounded-full transition-all"
                  style={{
                    width: `${(progress.completed / progress.total) * 100}%`,
                  }}
                />
              </div>
              <div className="flex items-center justify-between mt-4 text-sm text-gray-600">
                <span>Завершено: {progress.completed} из {progress.total} уроков</span>
                <span>В процессе: {progress.in_progress}</span>
              </div>
            </div>
          )}

          {enrollment.final_grade && (
            <div className="bg-green-50 border border-green-200 rounded-lg p-4 mb-6">
              <div className="flex items-center justify-between">
                <div className="flex items-center">
                  <CheckCircle className="h-5 w-5 text-green-600 mr-2" />
                  <span className="font-semibold text-green-900">
                    Финальная оценка: {enrollment.final_grade}%
                  </span>
                </div>
                {enrollment.status === 'completed' && (
                  <div className="flex items-center gap-3">
                    {certificate ? (
                      <Link
                        to="/certificates"
                        className="flex items-center px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700"
                      >
                        <Award className="h-4 w-4 mr-2" />
                        Посмотреть сертификат
                      </Link>
                    ) : (
                      <button
                        onClick={handleIssueCertificate}
                        disabled={issuing}
                        className="flex items-center px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:bg-gray-400"
                      >
                        <Award className="h-4 w-4 mr-2" />
                        {issuing ? 'Выдача...' : 'Получить сертификат'}
                      </button>
                    )}
                  </div>
                )}
              </div>
            </div>
          )}
        </div>

        {course.modules && course.modules.length > 0 && (
          <div className="bg-white rounded-lg shadow-sm p-8">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Программа курса</h2>
            <div className="space-y-4">
              {course.modules.map((module) => (
                <div key={module.id} className="border border-gray-200 rounded-lg overflow-hidden">
                  <div className="bg-gray-50 px-6 py-4 flex items-center justify-between">
                    <div>
                      <h3 className="font-semibold text-gray-900">
                        Модуль {module.order_number}: {module.title}
                      </h3>
                      <p className="text-sm text-gray-600 mt-1">{module.description}</p>
                    </div>
                    <span className="text-sm text-gray-500">
                      {module.lessons?.length || 0} уроков
                    </span>
                  </div>
                  {module.lessons && module.lessons.length > 0 && (
                    <div className="px-6 py-4">
                      {module.lessons.map((lesson) => (
                        <Link
                          key={lesson.id}
                          to={`/courses/${course.id}/lessons/${lesson.id}`}
                          className="flex items-center justify-between py-3 border-b border-gray-100 last:border-0 hover:bg-gray-50 px-2 -mx-2 rounded transition-colors"
                        >
                          <div className="flex items-center space-x-3">
                            <div className="flex-shrink-0 w-8 h-8 rounded-full bg-indigo-100 flex items-center justify-center text-indigo-600 font-medium text-sm">
                              {lesson.order_number}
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
                          <ChevronRight className="h-5 w-5 text-gray-400" />
                        </Link>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Секция отзывов */}
        {course && (
          <div className="bg-white rounded-lg shadow-sm p-8 mt-8">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold text-gray-900 flex items-center">
                <MessageSquare className="h-6 w-6 mr-2" />
                Отзывы ({reviews.length})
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
        )}
      </div>
    </div>
  );
};

export default EnrolledCourse;


