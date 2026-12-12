import io
from html import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

def pdf_report(title,data):
    output=io.BytesIO(); styles=getSampleStyleSheet(); story=[Paragraph('EduNexus AI',styles['Title']),Paragraph(escape(title),styles['Heading1']),Spacer(1,18)]
    def add(value, label=''):
        if label: story.append(Paragraph(escape(label.replace('_',' ').title()),styles['Heading3']))
        if isinstance(value,dict):
            for key,item in value.items(): add(item,key)
        elif isinstance(value,list):
            for item in value: add(item)
        else: story.append(Paragraph(escape(str(value)),styles['BodyText'])); story.append(Spacer(1,5))
    add(data)
    def footer(canvas,doc):
        canvas.setFont('Helvetica',9); canvas.setFillColor(colors.HexColor('#52627b')); canvas.drawString(40,25,'EduNexus AI | Private student report'); canvas.drawRightString(555,25,str(doc.page))
    SimpleDocTemplate(output,rightMargin=44,leftMargin=44,topMargin=40,bottomMargin=44).build(story,onFirstPage=footer,onLaterPages=footer)
    output.seek(0); return output
