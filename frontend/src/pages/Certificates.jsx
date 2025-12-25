import { useEffect, useState } from 'react';
import { Download, Award, Search, CheckCircle } from 'lucide-react';
import { certificateService } from '../services/api';
import { useAuth } from '../contexts/AuthContext';

const Certificates = () => {
  const { user } = useAuth();
  const [certificates, setCertificates] = useState([]);
  const [loading, setLoading] = useState(true);
  const [verifyNumber, setVerifyNumber] = useState('');
  const [verifyResult, setVerifyResult] = useState(null);
  const [verifying, setVerifying] = useState(false);

  useEffect(() => {
    const fetchCertificates = async () => {
      if (!user) return;
      try {
        const response = await certificateService.getCertificates();
        setCertificates(response.data.results || response.data || []);
      } catch (error) {
        console.error('Ошибка загрузки сертификатов:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchCertificates();
  }, [user]);

  const handleVerify = async (e) => {
    e.preventDefault();
    if (!verifyNumber.trim()) return;
    setVerifying(true);
    try {
      const response = await certificateService.verifyCertificate(verifyNumber.trim());
      setVerifyResult(response.data);
    } catch (error) {
      setVerifyResult({ valid: false, detail: 'Сертификат не найден' });
    } finally {
      setVerifying(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Мои сертификаты</h1>
          <p className="text-gray-600">Просмотр и проверка сертификатов о прохождении курсов</p>
        </div>

        {/* Проверка сертификата */}
        <div className="bg-white rounded-lg shadow-sm p-6 mb-8">
          <h2 className="text-xl font-semibold text-gray-900 mb-4 flex items-center">
            <Search className="h-6 w-6 mr-2" />
            Проверить сертификат по номеру
          </h2>
          <form onSubmit={handleVerify} className="flex gap-4">
            <input
              type="text"
              value={verifyNumber}
              onChange={(e) => setVerifyNumber(e.target.value)}
              placeholder="Введите номер сертификата (например, CERT-...)"
              className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500"
            />
            <button
              type="submit"
              disabled={verifying}
              className="px-6 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50"
            >
              {verifying ? 'Проверка...' : 'Проверить'}
            </button>
          </form>
          {verifyResult && (
            <div
              className={`mt-4 p-4 rounded-lg ${
                verifyResult.valid
                  ? 'bg-green-50 border border-green-200'
                  : 'bg-red-50 border border-red-200'
              }`}
            >
              {verifyResult.valid ? (
                <div>
                  <div className="flex items-center text-green-800 mb-2">
                    <CheckCircle className="h-5 w-5 mr-2" />
                    <strong>Сертификат действителен</strong>
                  </div>
                  {verifyResult.certificate && (
                    <div className="text-sm text-gray-700">
                      <p>
                        <strong>Курс:</strong> {verifyResult.certificate.course_title}
                      </p>
                      <p>
                        <strong>Студент:</strong> {verifyResult.certificate.user_username}
                      </p>
                      <p>
                        <strong>Дата выдачи:</strong>{' '}
                        {new Date(verifyResult.certificate.issued_at).toLocaleDateString('ru-RU')}
                      </p>
                    </div>
                  )}
                </div>
              ) : (
                <p className="text-red-800">{verifyResult.detail || 'Сертификат не найден'}</p>
              )}
            </div>
          )}
        </div>

        {/* Список сертификатов */}
        {loading ? (
          <div className="text-center py-12">
            <p className="text-gray-600">Загрузка сертификатов...</p>
          </div>
        ) : certificates.length === 0 ? (
          <div className="bg-white rounded-lg shadow-sm p-8 text-center">
            <Award className="h-16 w-16 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-600">У вас пока нет сертификатов</p>
            <p className="text-sm text-gray-500 mt-2">
              Сертификаты выдаются автоматически после завершения курсов
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {certificates.map((certificate) => (
              <div
                key={certificate.id}
                className="bg-white rounded-lg shadow-sm p-6 hover:shadow-md transition-shadow"
              >
                <div className="flex items-center justify-between mb-4">
                  <Award className="h-8 w-8 text-indigo-600" />
                  {certificate.pdf_file && (
                    <a
                      href={certificate.pdf_url}
                      download
                      className="text-indigo-600 hover:text-indigo-700"
                    >
                      <Download className="h-5 w-5" />
                    </a>
                  )}
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">
                  {certificate.course_title}
                </h3>
                <p className="text-sm text-gray-600 mb-4">
                  Номер: {certificate.certificate_number}
                </p>
                <p className="text-sm text-gray-500">
                  Выдан: {new Date(certificate.issued_at).toLocaleDateString('ru-RU')}
                </p>
                {certificate.pdf_file ? (
                  <button
                    onClick={async () => {
                      try {
                        const response = await certificateService.downloadPdf(certificate.id);
                        const url = window.URL.createObjectURL(new Blob([response.data]));
                        const link = document.createElement('a');
                        link.href = url;
                        link.setAttribute('download', `${certificate.certificate_number}.pdf`);
                        document.body.appendChild(link);
                        link.click();
                        link.remove();
                        window.URL.revokeObjectURL(url);
                      } catch (error) {
                        alert('Ошибка скачивания PDF');
                      }
                    }}
                    className="mt-4 w-full text-center px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700"
                  >
                    Скачать PDF
                  </button>
                ) : (
                  <p className="mt-4 text-sm text-gray-500 text-center">
                    PDF в процессе генерации
                  </p>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default Certificates;

