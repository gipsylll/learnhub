import html
import io
import os
import platform
from uuid import UUID

from django.core.exceptions import ValidationError
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from apps.certificates.models import Certificate
from apps.enrollments.models import CourseEnrollment, EnrollmentStatus


class CertificateService:
    @staticmethod
    def create_certificate(enrollment_id: UUID) -> Certificate:
        """Создаёт сертификат для завершённого курса."""
        try:
            enrollment = CourseEnrollment.objects.get(id=enrollment_id)
        except CourseEnrollment.DoesNotExist:
            raise ValueError("Зачисление на курс не найдено")

        if enrollment.status != EnrollmentStatus.COMPLETED:
            raise ValidationError("Сертификат можно выдать только для завершённого курса")

        if hasattr(enrollment, "certificate"):
            raise ValidationError("Сертификат для этого зачисления уже существует")

        certificate = Certificate.objects.create(enrollment=enrollment)
        return certificate

    @staticmethod
    def get_certificate(certificate_number: str) -> Certificate | None:
        """Получает сертификат по номеру."""
        try:
            return Certificate.objects.get(certificate_number=certificate_number)
        except Certificate.DoesNotExist:
            return None

    @staticmethod
    def _draw_logo_header(canvas_obj, doc):
        """Рисует логотип в верхнем левом углу."""
        page_width, page_height = landscape(A4)

        # Фиолетовый квадрат
        canvas_obj.setFillColor(colors.HexColor("#5238E8"))
        canvas_obj.rect(2 * cm, page_height - 3 * cm, 2.5 * cm, 2.5 * cm, fill=1, stroke=0)

        # Белая книга внутри квадрата
        canvas_obj.setFillColor(colors.white)
        canvas_obj.setStrokeColor(colors.white)
        canvas_obj.setLineWidth(2)
        # Левая страница книги
        canvas_obj.rect(2.4 * cm, page_height - 3.5 * cm, 0.6 * cm, 0.9 * cm, fill=0, stroke=1)
        # Правая страница книги
        canvas_obj.rect(3.2 * cm, page_height - 3.5 * cm, 0.6 * cm, 0.9 * cm, fill=0, stroke=1)
        # Переплет (линия в центре)
        canvas_obj.line(2.9 * cm, page_height - 3.5 * cm, 2.9 * cm, page_height - 2.6 * cm)

        # Текст LearnHub (используем шрифт, который точно поддерживает латиницу)
        canvas_obj.setFillColor(colors.HexColor("#1A1A1A"))
        font_name = CertificateService._get_font_name(is_bold=True)
        canvas_obj.setFont(font_name, 16)
        canvas_obj.drawString(4.8 * cm, page_height - 3.2 * cm, "LearnHub")

    @staticmethod
    def _register_fonts():
        """Регистрирует шрифты для поддержки кириллицы."""
        font_candidates = []
        system = platform.system()

        if system == "Darwin":  # macOS
            font_candidates = [
                "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",  # Лучший вариант для кириллицы
                "/System/Library/Fonts/Supplemental/Arial.ttf",
                "/Library/Fonts/Arial Unicode.ttf",
                "/Library/Fonts/Arial.ttf",
            ]
        elif system == "Linux":
            font_candidates = [
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            ]
        elif system == "Windows":
            font_candidates = [
                "C:/Windows/Fonts/arial.ttf",
                "C:/Windows/Fonts/ARIAL.TTF",
                "C:/Windows/Fonts/calibri.ttf",
            ]

        # Пытаемся найти обычный вариант шрифта
        font_path = None
        for candidate in font_candidates:
            if os.path.exists(candidate):
                font_path = candidate
                break

        if font_path:
            try:
                # Регистрируем обычный вариант
                pdfmetrics.registerFont(TTFont("CyrillicFont", font_path))

                # Пытаемся найти жирный вариант
                bold_path = None
                if system == "Darwin":
                    # Для macOS пробуем разные варианты
                    base_dir = os.path.dirname(font_path)
                    base_name = os.path.basename(font_path)
                    if "Arial Unicode" in base_name:
                        # Для Arial Unicode используем Arial Bold
                        bold_path = os.path.join(base_dir, "Arial Bold.ttf")
                        if not os.path.exists(bold_path):
                            bold_path = font_path  # Fallback на обычный Unicode
                    elif "Arial" in base_name:
                        bold_path = os.path.join(base_dir, "Arial Bold.ttf")
                    else:
                        bold_path = font_path.replace(".ttf", "-Bold.ttf")
                elif system == "Linux":
                    bold_path = font_path.replace(".ttf", "-Bold.ttf")
                    if "DejaVu" in font_path:
                        bold_path = font_path.replace("DejaVuSans.ttf", "DejaVuSans-Bold.ttf")
                    elif "Liberation" in font_path:
                        bold_path = font_path.replace("LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf")
                else:  # Windows
                    bold_path = font_path.replace("arial.ttf", "arialbd.ttf").replace("ARIAL.TTF", "ARIALBD.TTF")
                    if not os.path.exists(bold_path):
                        bold_path = font_path

                # Если жирный вариант не найден, используем обычный
                if bold_path and os.path.exists(bold_path):
                    pdfmetrics.registerFont(TTFont("CyrillicFont-Bold", bold_path))
                else:
                    # Используем обычный шрифт как жирный (reportlab может эмулировать жирность)
                    pdfmetrics.registerFont(TTFont("CyrillicFont-Bold", font_path))

            except Exception as e:
                # Если не удалось зарегистрировать, используем стандартные шрифты
                # В продакшене здесь можно добавить логирование
                import sys

                print(f"Warning: Could not register font {font_path}: {e}", file=sys.stderr)

    @staticmethod
    def _get_font_name(is_bold: bool = False) -> str:
        """Возвращает имя зарегистрированного шрифта."""
        registered_fonts = pdfmetrics.getRegisteredFontNames()
        if is_bold:
            if "CyrillicFont-Bold" in registered_fonts:
                return "CyrillicFont-Bold"
            # Если жирный вариант не найден, пробуем обычный
            if "CyrillicFont" in registered_fonts:
                return "CyrillicFont"
        elif "CyrillicFont" in registered_fonts:
            return "CyrillicFont"
        # Fallback на стандартные шрифты
        return "Helvetica-Bold" if is_bold else "Helvetica"

    @staticmethod
    def generate_pdf(certificate: Certificate) -> io.BytesIO:
        """Генерирует PDF сертификата."""
        # Регистрируем шрифты перед использованием
        CertificateService._register_fonts()

        buffer = io.BytesIO()

        doc = SimpleDocTemplate(
            buffer,
            pagesize=landscape(A4),
            rightMargin=3 * cm,
            leftMargin=3 * cm,
            topMargin=2 * cm,
            bottomMargin=2 * cm,
        )

        styles = getSampleStyleSheet()

        # Получаем имена шрифтов с поддержкой кириллицы
        font_normal = CertificateService._get_font_name(is_bold=False)
        font_bold = CertificateService._get_font_name(is_bold=True)

        # Стиль для заголовка
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Heading1"],
            fontSize=36,
            textColor=colors.HexColor("#1a1a1a"),
            spaceAfter=40,
            alignment=TA_CENTER,
            fontName=font_bold,
            leading=42,
        )

        # Стиль для основного текста
        text_style = ParagraphStyle(
            "CustomText",
            parent=styles["Normal"],
            fontSize=16,
            textColor=colors.HexColor("#333333"),
            spaceAfter=25,
            alignment=TA_CENTER,
            fontName=font_normal,
            leading=20,
        )

        # Стиль для имени студента
        name_style = ParagraphStyle(
            "CustomName",
            parent=text_style,
            fontSize=22,
            textColor=colors.HexColor("#1a1a1a"),
            spaceAfter=20,
            fontName=font_bold,
            leading=26,
        )

        # Стиль для названия курса
        course_style = ParagraphStyle(
            "CustomCourse",
            parent=text_style,
            fontSize=20,
            textColor=colors.HexColor("#5238E8"),
            spaceAfter=25,
            fontName=font_bold,
            leading=24,
        )

        # Стиль для оценки
        grade_style = ParagraphStyle(
            "CustomGrade",
            parent=text_style,
            fontSize=18,
            textColor=colors.HexColor("#1a1a1a"),
            spaceAfter=20,
            fontName=font_normal,
            leading=22,
        )

        # Стиль для даты
        date_style = ParagraphStyle(
            "CustomDate",
            parent=text_style,
            fontSize=14,
            textColor=colors.HexColor("#666666"),
            spaceAfter=30,
            fontName=font_normal,
            leading=18,
        )

        # Стиль для номера сертификата
        number_style = ParagraphStyle(
            "CustomNumber",
            parent=styles["Normal"],
            fontSize=11,
            textColor=colors.HexColor("#999999"),
            alignment=TA_CENTER,
            fontName=font_normal,
            leading=14,
        )

        # Функция для безопасного экранирования HTML
        def escape_html(text):
            """Экранирует HTML специальные символы."""
            return html.escape(str(text))

        story = []
        story.append(Spacer(1, 4 * cm))

        # Заголовок
        title = Paragraph(escape_html("СЕРТИФИКАТ"), title_style)
        story.append(title)
        story.append(Spacer(1, 2 * cm))

        # Вводный текст
        intro_text = Paragraph(
            escape_html("Настоящим подтверждается, что"),
            text_style,
        )
        story.append(intro_text)
        story.append(Spacer(1, 0.5 * cm))

        # Имя студента
        student_name = certificate.enrollment.user.get_full_name() or certificate.enrollment.user.username
        name_text = Paragraph(
            f"<b>{escape_html(student_name)}</b>",
            name_style,
        )
        story.append(name_text)
        story.append(Spacer(1, 1 * cm))

        # Текст о курсе
        course_text = Paragraph(
            escape_html("успешно завершил(а) курс"),
            text_style,
        )
        story.append(course_text)
        story.append(Spacer(1, 0.8 * cm))

        # Название курса
        course_title_text = escape_html(certificate.enrollment.course.title)
        course_title = Paragraph(
            f'<font color="#5238E8"><b>"{course_title_text}"</b></font>',
            course_style,
        )
        story.append(course_title)
        story.append(Spacer(1, 2 * cm))

        # Финальная оценка
        if certificate.enrollment.final_grade:
            grade_value = escape_html(str(certificate.enrollment.final_grade))
            grade_text = Paragraph(
                f"Финальная оценка: {grade_value}%",
                grade_style,
            )
            story.append(grade_text)
            story.append(Spacer(1, 1.5 * cm))

        # Дата выдачи
        date_str = certificate.issued_at.strftime("%d.%m.%Y")
        date_text = Paragraph(
            f"Дата выдачи: {date_str}",
            date_style,
        )
        story.append(date_text)
        story.append(Spacer(1, 3 * cm))

        # Номер сертификата
        cert_number = escape_html(certificate.certificate_number)
        number_text = Paragraph(
            f"Номер сертификата: {cert_number}",
            number_style,
        )
        story.append(number_text)

        # Строим документ с логотипом на каждой странице
        def on_first_page(canvas_obj, doc):
            CertificateService._draw_logo_header(canvas_obj, doc)

        def on_later_pages(canvas_obj, doc):
            CertificateService._draw_logo_header(canvas_obj, doc)

        doc.build(story, onFirstPage=on_first_page, onLaterPages=on_later_pages)
        buffer.seek(0)
        return buffer

    @staticmethod
    def save_pdf_to_certificate(certificate: Certificate) -> None:
        """Генерирует и сохраняет PDF для сертификата."""
        pdf_buffer = CertificateService.generate_pdf(certificate)
        filename = f"{certificate.certificate_number}.pdf"
        certificate.pdf_file.save(filename, pdf_buffer, save=True)

    @staticmethod
    def issue_certificate(enrollment_id: UUID) -> Certificate:
        """Выдаёт сертификат (создаёт и генерирует PDF)."""
        certificate = CertificateService.create_certificate(enrollment_id)
        CertificateService.save_pdf_to_certificate(certificate)
        return certificate
