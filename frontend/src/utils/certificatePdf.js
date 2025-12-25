import html2pdf from 'html2pdf.js';

/**
 * Генерирует PDF сертификата
 * @param {Object} certificateData - Данные сертификата
 * @param {string} certificateData.certificateNumber - Номер сертификата
 * @param {string} certificateData.studentName - Имя студента
 * @param {string} certificateData.courseTitle - Название курса
 * @param {number|null} certificateData.finalGrade - Финальная оценка (опционально)
 * @param {string} certificateData.issuedAt - Дата выдачи (ISO строка)
 * @returns {Promise<Blob>} - PDF файл как Blob
 */
export async function generateCertificatePdf(certificateData) {
  const { certificateNumber, studentName, courseTitle, finalGrade, issuedAt } = certificateData;

  const date = new Date(issuedAt);
  const dateText = date.toLocaleDateString('ru-RU', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
  });

  // Создаем HTML для сертификата
  const htmlContent = `
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="UTF-8">
      <style>
        * {
          margin: 0;
          padding: 0;
          box-sizing: border-box;
        }
        body {
          margin: 0;
          padding: 0;
          font-family: 'Arial', 'Helvetica', sans-serif;
          background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
          width: 1123px;
          height: 794px;
          position: relative;
          overflow: hidden;
        }
        .certificate-container {
          width: 1123px;
          height: 794px;
          position: relative;
          padding: 60px 100px;
          box-sizing: border-box;
          background: white;
          box-shadow: 0 0 30px rgba(0, 0, 0, 0.1);
          border: 8px solid #5238E8;
        }
        /* Декоративная рамка */
        .border-decoration {
          position: absolute;
          border: 2px solid #E0E7FF;
          top: 40px;
          left: 40px;
          right: 40px;
          bottom: 40px;
          pointer-events: none;
        }
        .logo {
          position: absolute;
          top: 60px;
          left: 100px;
          display: flex;
          align-items: center;
          gap: 20px;
          z-index: 10;
        }
        .logo-square {
          width: 80px;
          height: 80px;
          background: linear-gradient(135deg, #5238E8 0%, #7C3AED 100%);
          border-radius: 12px;
          position: relative;
          box-shadow: 0 4px 12px rgba(82, 56, 232, 0.3);
          display: flex;
          align-items: center;
          justify-content: center;
        }
        .logo-book {
          position: relative;
          width: 100%;
          height: 100%;
          display: flex;
          align-items: center;
          justify-content: center;
        }
        .logo-book-left {
          position: absolute;
          left: 22px;
          top: 50%;
          transform: translateY(-50%);
          width: 18px;
          height: 28px;
          border: 2.5px solid white;
          border-radius: 2px 0 0 2px;
          background: transparent;
        }
        .logo-book-right {
          position: absolute;
          right: 22px;
          top: 50%;
          transform: translateY(-50%);
          width: 18px;
          height: 28px;
          border: 2.5px solid white;
          border-radius: 0 2px 2px 0;
          background: transparent;
        }
        .logo-book-spine {
          position: absolute;
          left: 50%;
          top: 50%;
          transform: translate(-50%, -50%);
          width: 2px;
          height: 28px;
          background: white;
        }
        .logo-text {
          font-size: 28pt;
          font-weight: bold;
          color: #1A1A1A;
          letter-spacing: -0.5px;
        }
        .content {
          text-align: center;
          margin-top: 200px;
        }
        .title {
          font-size: 48pt;
          font-weight: bold;
          color: #5238E8;
          margin-bottom: 50pt;
          letter-spacing: 4px;
          text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.1);
        }
        .intro {
          font-size: 18pt;
          color: #4B5563;
          margin-bottom: 30pt;
          line-height: 1.6;
        }
        .student-name {
          font-size: 32pt;
          font-weight: bold;
          color: #1a1a1a;
          margin-bottom: 35pt;
          padding: 20px 40px;
          background: linear-gradient(135deg, #F3F4F6 0%, #E5E7EB 100%);
          border-radius: 12px;
          display: inline-block;
          border: 2px solid #D1D5DB;
        }
        .course-intro {
          font-size: 18pt;
          color: #4B5563;
          margin-bottom: 25pt;
          line-height: 1.6;
        }
        .course-title {
          font-size: 28pt;
          font-weight: bold;
          color: #5238E8;
          margin-bottom: 35pt;
          padding: 20px 50px;
          background: linear-gradient(135deg, #EEF2FF 0%, #E0E7FF 100%);
          border-radius: 12px;
          display: inline-block;
          border: 2px solid #C7D2FE;
          box-shadow: 0 4px 12px rgba(82, 56, 232, 0.1);
        }
        .grade {
          font-size: 22pt;
          color: #059669;
          margin-bottom: 30pt;
          font-weight: 600;
          padding: 15px 30px;
          background: linear-gradient(135deg, #D1FAE5 0%, #A7F3D0 100%);
          border-radius: 10px;
          display: inline-block;
          border: 2px solid #6EE7B7;
        }
        .date {
          font-size: 16pt;
          color: #6B7280;
          margin-bottom: 50pt;
          font-weight: 500;
        }
        .cert-number {
          font-size: 12pt;
          color: #9CA3AF;
          font-family: 'Courier New', monospace;
          letter-spacing: 1px;
        }
        /* Декоративные элементы */
        .decoration-top {
          position: absolute;
          top: 0;
          left: 0;
          right: 0;
          height: 6px;
          background: linear-gradient(90deg, #5238E8 0%, #7C3AED 50%, #5238E8 100%);
        }
        .decoration-bottom {
          position: absolute;
          bottom: 0;
          left: 0;
          right: 0;
          height: 6px;
          background: linear-gradient(90deg, #5238E8 0%, #7C3AED 50%, #5238E8 100%);
        }
      </style>
    </head>
    <body>
      <div class="certificate-container">
        <div class="decoration-top"></div>
        <div class="border-decoration"></div>
        <div class="logo">
          <div class="logo-square">
            <div class="logo-book">
              <div class="logo-book-left"></div>
              <div class="logo-book-right"></div>
              <div class="logo-book-spine"></div>
            </div>
          </div>
          <div class="logo-text">LearnHub</div>
        </div>
        <div class="content">
          <div class="title">СЕРТИФИКАТ</div>
          <div class="intro">Настоящим подтверждается, что</div>
          <div class="student-name">${escapeHtml(studentName)}</div>
          <div class="course-intro">успешно завершил(а) курс</div>
          <div class="course-title">"${escapeHtml(courseTitle)}"</div>
          ${finalGrade !== null && finalGrade !== undefined ? `<div class="grade">Финальная оценка: ${finalGrade}%</div>` : ''}
          <div class="date">Дата выдачи: ${dateText}</div>
          <div class="cert-number">Номер сертификата: ${escapeHtml(certificateNumber)}</div>
        </div>
        <div class="decoration-bottom"></div>
      </div>
    </body>
    </html>
  `;

  // Создаем временный контейнер для рендеринга
  const container = document.createElement('div');
  container.style.position = 'absolute';
  container.style.left = '-9999px';
  container.style.top = '0';
  container.style.width = '1123px';
  container.style.height = '794px';
  container.style.overflow = 'hidden';
  document.body.appendChild(container);

  // Создаем iframe для изоляции стилей
  const iframe = document.createElement('iframe');
  iframe.style.width = '1123px';
  iframe.style.height = '794px';
  iframe.style.border = 'none';
  container.appendChild(iframe);

  return new Promise((resolve, reject) => {
    iframe.onload = async () => {
      try {
        const iframeDoc = iframe.contentDocument || iframe.contentWindow.document;
        iframeDoc.open();
        iframeDoc.write(htmlContent);
        iframeDoc.close();

        // Ждем, чтобы контент отрендерился
        await new Promise((r) => setTimeout(r, 500));

        const opt = {
          margin: 0,
          filename: 'certificate.pdf',
          image: { type: 'jpeg', quality: 0.98 },
          html2canvas: {
            scale: 2,
            useCORS: true,
            letterRendering: true,
            width: 1123,
            height: 794,
            windowWidth: 1123,
            windowHeight: 794,
          },
          jsPDF: {
            unit: 'mm',
            format: 'a4',
            orientation: 'landscape',
            compress: true,
          },
        };

        const pdfBlob = await html2pdf().set(opt).from(iframeDoc.body).outputPdf('blob');
        document.body.removeChild(container);
        resolve(pdfBlob);
      } catch (error) {
        document.body.removeChild(container);
        reject(error);
      }
    };

    iframe.onerror = () => {
      document.body.removeChild(container);
      reject(new Error('Ошибка загрузки iframe'));
    };

    iframe.src = 'about:blank';
  });
}

/**
 * Экранирует HTML специальные символы
 */
function escapeHtml(text) {
  const map = {
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#039;',
  };
  return String(text).replace(/[&<>"']/g, (m) => map[m]);
}
