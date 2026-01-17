import { useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import api from './services/api';
import Header from './components/Header';
import Footer from './components/Footer';
import Home from './pages/Home';
import Courses from './pages/Courses';
import CourseDetail from './pages/CourseDetail';
import Lesson from './pages/Lesson';
import MyCourses from './pages/MyCourses';
import EnrolledCourse from './pages/EnrolledCourse';
import Login from './pages/Login';
import Register from './pages/Register';
import Profile from './pages/Profile';
import Submissions from './pages/Submissions';
import SubmissionDetail from './pages/SubmissionDetail';
import SubmitAssignment from './pages/SubmitAssignment';
import LessonAssignments from './pages/LessonAssignments';
import ReviewSubmissions from './pages/ReviewSubmissions';
import Certificates from './pages/Certificates';
import CreateCourse from './pages/CreateCourse';
import CreateModule from './pages/CreateModule';
import CreateLesson from './pages/CreateLesson';
import TeacherDashboard from './pages/TeacherDashboard';

function App() {
  useEffect(() => {
    // Получаем CSRF токен при загрузке приложения
    api.get('/csrf/').catch(() => {
      // Игнорируем ошибки
    });
  }, []);

  return (
    <AuthProvider>
      <Router>
        <div className="flex flex-col min-h-screen">
          <Header />
          <main className="flex-grow">
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/teacher/dashboard" element={<TeacherDashboard />} />
              <Route path="/courses" element={<Courses />} />
              <Route path="/courses/create" element={<CreateCourse />} />
              <Route path="/courses/:courseId" element={<CourseDetail />} />
              <Route path="/courses/:courseId/modules/create" element={<CreateModule />} />
              <Route path="/courses/:courseId/modules/:moduleId/lessons/create" element={<CreateLesson />} />
              <Route path="/courses/:courseId/lessons/:lessonId" element={<Lesson />} />
              <Route path="/courses/:courseId/lessons/:lessonId/assignments" element={<LessonAssignments />} />
              <Route path="/my-courses" element={<MyCourses />} />
              <Route path="/my-courses/:id" element={<EnrolledCourse />} />
              <Route path="/submissions" element={<Submissions />} />
              <Route path="/submissions/:id" element={<SubmissionDetail />} />
              <Route path="/review-submissions" element={<ReviewSubmissions />} />
              <Route path="/assignments/:assignmentId/submit" element={<SubmitAssignment />} />
              <Route path="/certificates" element={<Certificates />} />
              <Route path="/login" element={<Login />} />
              <Route path="/register" element={<Register />} />
              <Route path="/profile" element={<Profile />} />
            </Routes>
          </main>
          <Footer />
        </div>
      </Router>
    </AuthProvider>
  );
}

export default App;

