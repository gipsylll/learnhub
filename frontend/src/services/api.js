import axios from 'axios';

// Создаем экземпляр axios с базовой конфигурацией
const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: true, // Для работы с CSRF токенами и сессиями
});

// Интерцептор для добавления CSRF токена к запросам
api.interceptors.request.use(
  (config) => {
    // Получаем CSRF токен из cookies
    const csrfToken = document.cookie
      .split('; ')
      .find((row) => row.startsWith('csrftoken='))
      ?.split('=')[1];
    
    if (csrfToken) {
      config.headers['X-CSRFToken'] = csrfToken;
    }
    
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Интерцептор для обработки ошибок
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 || error.response?.status === 403) {
      // Неавторизован или запрещено - очищаем данные пользователя
      localStorage.removeItem('user');
      // Если это не страница логина/регистрации, можно перенаправить
      if (!window.location.pathname.includes('/login') && !window.location.pathname.includes('/register')) {
        // Редирект будет обработан в компонентах
      }
    }
    return Promise.reject(error);
  }
);

// Сервис для работы с аутентификацией
export const authService = {
  login: (credentials) => api.post('/accounts/login/', credentials),
  register: (data) => api.post('/accounts/register/', data),
  logout: () => api.post('/accounts/logout/'),
  getProfile: () => api.get('/accounts/profile/'),
  updateProfile: (data) => {
    const formData = new FormData();
    if (data.display_name !== undefined) formData.append('display_name', data.display_name);
    if (data.bio !== undefined) formData.append('bio', data.bio);
    if (data.timezone !== undefined) formData.append('timezone', data.timezone);
    if (data.language !== undefined) formData.append('language', data.language);
    if (data.avatar) formData.append('avatar', data.avatar);
    return api.patch('/accounts/profile/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
};

// Сервис для работы с курсами
export const courseService = {
  getCourses: (params = {}) => api.get('/catalog/courses/', { params }),
  getCourse: (id) => api.get(`/catalog/courses/${id}/`),
  getCourseWithTests: (id) => api.get(`/catalog/courses/${id}/full/`),
  createCourse: (data) => api.post('/catalog/courses/create/', data),
  updateCourse: (id, data) => api.patch(`/catalog/courses/${id}/update/`, data),
  publishCourse: (id) => api.post(`/catalog/courses/${id}/publish/`),
};

// Сервис для работы с модулями
export const moduleService = {
  getModules: (courseId) => api.get(`/catalog/courses/${courseId}/modules/`),
  getAllModules: () => api.get('/catalog/modules/'),
  getModule: (id) => api.get(`/catalog/modules/${id}/`),
  createModule: (courseId, data) => api.post(`/catalog/courses/${courseId}/modules/create/`, data),
  updateModule: (id, data) => api.patch(`/catalog/modules/${id}/update/`, data),
};

// Сервис для работы с уроками
export const lessonService = {
  getLessons: (moduleId) => api.get(`/catalog/modules/${moduleId}/lessons/`),
  getAllLessons: () => api.get('/catalog/lessons/'),
  getLesson: (id) => api.get(`/catalog/lessons/${id}/`),
  createLesson: (moduleId, data) => api.post(`/catalog/modules/${moduleId}/lessons/create/`, data),
  updateLesson: (id, data) => api.patch(`/catalog/lessons/${id}/update/`, data),
};

// Сервис для работы с записями на курсы
export const enrollmentService = {
  getEnrollments: (params = {}) => api.get('/enrollments/', { params }),
  getEnrollment: (id) => api.get(`/enrollments/${id}/`),
  enroll: (courseId) => api.post('/enrollments/create/', { course_id: courseId }),
  createEnrollment: (courseId) => api.post('/enrollments/create/', { course_id: courseId }),
};

// Сервис для работы с прогрессом
export const progressService = {
  getProgress: (enrollmentId) => api.get(`/enrollments/${enrollmentId}/progress/`),
  updateProgress: (enrollmentId, lessonId, data) =>
    api.patch(`/enrollments/${enrollmentId}/lessons/${lessonId}/progress/`, data),
};

// Сервис для работы с заданиями
export const assignmentService = {
  getAssignments: (params = {}) => api.get('/assignments/assignments/', { params }),
  getAssignment: (id) => api.get(`/assignments/assignments/${id}/`),
  createAssignment: (data) => api.post('/assignments/assignments/', data),
  updateAssignment: (id, data) => api.patch(`/assignments/assignments/${id}/`, data),
  deleteAssignment: (id) => api.delete(`/assignments/assignments/${id}/`),
};

// Сервис для работы с submissions
export const submissionService = {
  getSubmissions: (params = {}) => api.get('/submissions/submissions/', { params }),
  getSubmission: (id) => api.get(`/submissions/submissions/${id}/`),
  getSubmissionsForReview: (params = {}) => api.get('/submissions/submissions-review/', { params }),
  createSubmission: (data) => {
    const formData = new FormData();
    if (data.assignment) formData.append('assignment', data.assignment);
    if (data.content !== undefined) formData.append('content', data.content);
    if (data.file) formData.append('file', data.file);
    return api.post('/submissions/submissions/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  updateSubmission: (id, data) => {
    const formData = new FormData();
    if (data.content !== undefined) formData.append('content', data.content);
    if (data.file !== undefined && data.file !== null) {
      formData.append('file', data.file);
    }
    return api.patch(`/submissions/submissions/${id}/`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  submitSubmission: (id) => api.post(`/submissions/submissions/${id}/submit/`),
  resubmitSubmission: (id, data) => {
    const formData = new FormData();
    if (data.content !== undefined) formData.append('content', data.content);
    if (data.file) formData.append('file', data.file);
    return api.post(`/submissions/submissions/${id}/resubmit/`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  reviewSubmission: (id, data) => api.post(`/submissions/submissions-review/${id}/review/`, data),
};

// Сервис для работы с сертификатами
export const certificateService = {
  getCertificates: () => api.get('/certificates/certificates/'),
  getCertificate: (id) => api.get(`/certificates/certificates/${id}/`),
  getCertificateByNumber: (number) => api.get(`/certificates/certificates/by_number/?number=${number}`),
  verifyCertificate: (number) => api.get(`/certificates/verify/verify/?number=${number}`),
  issueCertificate: (enrollmentId) => api.post('/certificates/certificates/issue/', { enrollment_id: enrollmentId }),
  uploadPdf: (id, pdfBlob) => {
    const formData = new FormData();
    formData.append('pdf_file', pdfBlob, 'certificate.pdf');
    return api.post(`/certificates/certificates/${id}/upload_pdf/`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  downloadPdf: (id) => api.get(`/certificates/certificates/${id}/download_pdf/`, { responseType: 'blob' }),
};

// Сервис для работы с отзывами курсов
export const reviewService = {
  getReviews: (params = {}) => api.get('/catalog/reviews/', { params }),
  getReview: (id) => api.get(`/catalog/reviews/${id}/`),
  createReview: (data) => api.post('/catalog/reviews/create/', data),
  updateReview: (id, data) => api.patch(`/catalog/reviews/${id}/`, data),
  deleteReview: (id) => api.delete(`/catalog/reviews/${id}/`),
};

// Экспортируем базовый экземпляр для прямого использования
export default api;
