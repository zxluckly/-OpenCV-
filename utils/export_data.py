import os
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import cm
import matplotlib.pyplot as plt
from io import BytesIO
from config import EXPORT_DIR


plt.rcParams["font.family"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]  # 兼容Windows/Linux
plt.rcParams["axes.unicode_minus"] = False  # 解决负号显示为方块的问题
class DataExporter:
    @staticmethod
    def export_to_excel(user_name, records, filename=None):
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{user_name}_训练记录_{timestamp}.xlsx"
        
        filepath = os.path.join(EXPORT_DIR, filename)
        
        wb = Workbook()
        ws = wb.active
        ws.title = "训练记录"
        
        headers = ['序号', '训练日期', '动作类型', '得分', '时长(秒)', '错误详情']
        ws.append(headers)
        
        header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
        header_font = Font(bold=True, color='FFFFFF')
        
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center')
        
        for idx, record in enumerate(records, 1):
            ws.append([
                idx,
                record.training_date.strftime('%Y-%m-%d %H:%M:%S') if isinstance(record.training_date, datetime) else str(record.training_date),
                record.action_type,
                round(record.score, 2),
                round(record.duration, 2),
                record.error_details
            ])
        
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(50, max_length + 2)
            ws.column_dimensions[column_letter].width = adjusted_width
        
        wb.save(filepath)
        return filepath
    
    @staticmethod
    def export_to_pdf(user_name, records, chart_images, filename=None):
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{user_name}_康复报告_{timestamp}.pdf"
        
        filepath = os.path.join(EXPORT_DIR, filename)
        
        c = canvas.Canvas(filepath, pagesize=A4)
        width, height = A4
        
        try:
            font_path = "C:/Windows/Fonts/simhei.ttf"
            pdfmetrics.registerFont(TTFont('SimHei', font_path))
            c.setFont('SimHei', 16)
        except:
            c.setFont('Helvetica', 16)
        
        c.drawString(2*cm, height - 2*cm, f"{user_name} - 康复训练报告")
        c.setFont('SimHei', 10)
        c.drawString(2*cm, height - 3*cm, f"生成日期: {datetime.now().strftime('%Y年%m月%d日')}")
        
        y_position = height - 4.5*cm
        c.drawString(2*cm, y_position, f"训练记录总数: {len(records)}")
        y_position -= 0.8*cm
        
        if records:
            avg_score = sum(r.score for r in records) / len(records)
            c.drawString(2*cm, y_position, f"平均得分: {avg_score:.2f}")
            y_position -= 0.8*cm
        
        y_position -= 1*cm
        c.setFont('SimHei', 12)
        c.drawString(2*cm, y_position, "近期训练记录:")
        y_position -= 0.8*cm
        
        c.setFont('SimHei', 9)
        for idx, record in enumerate(records[:15], 1):
            if y_position < 3*cm:
                c.showPage()
                c.setFont('SimHei', 9)
                y_position = height - 2*cm
            
            date_str = record.training_date.strftime('%Y-%m-%d %H:%M') if isinstance(record.training_date, datetime) else str(record.training_date)
            text = f"{idx}. {date_str} | {record.action_type} | 得分:{record.score:.1f} | 时长:{record.duration:.1f}s"
            c.drawString(2.5*cm, y_position, text)
            y_position -= 0.6*cm
        
        if chart_images:
            c.showPage()
            c.setFont('SimHei', 14)
            c.drawString(2*cm, height - 2*cm, "训练数据统计图表")
            
            y_pos = height - 4*cm
            for img_bytes in chart_images:
                if y_pos < 10*cm:
                    c.showPage()
                    y_pos = height - 2*cm
                
                try:
                    from PIL import Image
                    img = Image.open(BytesIO(img_bytes))
                    img_width = 16*cm
                    img_height = 10*cm
                    c.drawInlineImage(img, 2*cm, y_pos - img_height, width=img_width, height=img_height)
                    y_pos -= (img_height + 2*cm)
                except:
                    pass
        
        c.save()
        return filepath
