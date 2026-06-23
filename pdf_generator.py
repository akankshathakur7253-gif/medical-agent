"""
PDF Report Generator
Creates professional medical PDF reports
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from io import BytesIO
from datetime import datetime


def generate_pdf(report_data: dict, image_bytes: bytes = None) -> bytes:
    """
    Generate a professional PDF medical report.
    Returns PDF as bytes.
    """
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=18
    )
    
    # Styles
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#1e293b'),
        spaceAfter=12,
        spaceBefore=12,
        fontName='Helvetica-Bold',
        borderColor=colors.HexColor('#3b82f6'),
        borderWidth=2,
        borderPadding=5,
        leftIndent=0,
        backColor=colors.HexColor('#f1f5f9')
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#334155'),
        spaceAfter=10,
        alignment=TA_JUSTIFY,
        leading=16
    )
    
    warning_style = ParagraphStyle(
        'WarningStyle',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#92400e'),
        backColor=colors.HexColor('#fef3c7'),
        borderColor=colors.HexColor('#f59e0b'),
        borderWidth=1,
        borderPadding=10,
        spaceAfter=10
    )
    
    danger_style = ParagraphStyle(
        'DangerStyle',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#991b1b'),
        backColor=colors.HexColor('#fee2e2'),
        borderColor=colors.HexColor('#ef4444'),
        borderWidth=1,
        borderPadding=10,
        spaceAfter=10
    )
    
    # Build content
    story = []
    
    # Header
    story.append(Paragraph("🏥 MEDIReport AI", title_style))
    story.append(Paragraph("Professional Radiology Report", normal_style))
    story.append(Paragraph(f"Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", normal_style))
    story.append(Spacer(1, 20))
    
    # Disclaimer
    story.append(Paragraph(
        "⚠️ DISCLAIMER: This is an AI-generated report for educational purposes only. "
        "It must be reviewed by a qualified medical professional before any clinical use.",
        danger_style
    ))
    story.append(Spacer(1, 20))
    
    # Patient Information
    story.append(Paragraph("👤 PATIENT INFORMATION", heading_style))
    
    patient = report_data.get("patient_info", {})
    patient_data = [
        ["Name:", patient.get("name", "Unknown")],
        ["Age:", patient.get("age", "Unknown")],
        ["Gender:", patient.get("gender", "Unknown")],
        ["Patient ID:", patient.get("id", "N/A")],
        ["Clinical History:", patient.get("history", "Not provided")]
    ]
    
    patient_table = Table(patient_data, colWidths=[2*inch, 4*inch])
    patient_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#1e293b')),
        ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#334155')),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f8fafc')),
    ]))
    story.append(patient_table)
    story.append(Spacer(1, 20))
    
    # Imaging Details
    story.append(Paragraph("🔬 IMAGING DETAILS", heading_style))
    
    analysis = report_data.get("analysis", {})
    imaging_data = [
        ["Modality:", analysis.get("image_type", "Unknown")],
        ["Body Part:", analysis.get("body_part", "Unknown")],
        ["Analysis Date:", analysis.get("analyzed_at", "Unknown")[:10]]
    ]
    
    imaging_table = Table(imaging_data, colWidths=[2*inch, 4*inch])
    imaging_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#334155')),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f8fafc')),
    ]))
    story.append(imaging_table)
    story.append(Spacer(1, 20))
    
    # AI Analysis
    story.append(Paragraph("🔍 AI IMAGE ANALYSIS", heading_style))
    story.append(Paragraph(analysis.get("description", "No analysis available"), normal_style))
    story.append(Spacer(1, 20))
    
    # Findings
    story.append(Paragraph("📊 STRUCTURED FINDINGS", heading_style))
    
    findings = report_data.get("findings", {})
    findings_list = findings.get("findings", [])
    
    for i, finding in enumerate(findings_list, 1):
        significance = finding.get("significance", "unknown")
        
        if significance == "normal":
            color = colors.HexColor('#16a34a')
            bg_color = colors.HexColor('#f0fdf4')
            icon = "✅"
        elif significance == "abnormal":
            color = colors.HexColor('#d97706')
            bg_color = colors.HexColor('#fffbeb')
            icon = "⚠️"
        else:
            color = colors.HexColor('#dc2626')
            bg_color = colors.HexColor('#fef2f2')
            icon = "🚨"
        
        finding_style = ParagraphStyle(
            f'FindingStyle{i}',
            parent=normal_style,
            backColor=bg_color,
            borderColor=color,
            borderWidth=2,
            borderPadding=10,
            leftIndent=10,
            spaceAfter=10
        )
        
        finding_text = f"<b>{icon} Finding #{i}: {finding.get('location', 'Unknown')}</b><br/>"
        finding_text += f"{finding.get('observation', 'No details')}"
        
        story.append(Paragraph(finding_text, finding_style))
    
    # Abnormalities
    abnormalities = findings.get("abnormalities", [])
    if abnormalities:
        story.append(Spacer(1, 10))
        story.append(Paragraph("🚨 ABNORMALITIES DETECTED", heading_style))
        for ab in abnormalities:
            story.append(Paragraph(f"• {ab}", warning_style))
    
    story.append(Spacer(1, 20))
    
    # Full Report
    story.append(Paragraph("📋 FULL RADIOLOGY REPORT", heading_style))
    
    report = report_data.get("report", {})
    report_text = report.get("report_text", "No report generated")
    
    # Convert markdown-style to HTML
    report_text = report_text.replace("**", "<b>").replace("**", "</b>")
    report_text = report_text.replace("\n", "<br/>")
    
    story.append(Paragraph(report_text, normal_style))
    story.append(Spacer(1, 20))
    
    # Safety Warning
    if report.get("needs_human_review", False):
        story.append(Paragraph(
            "🚨 CRITICAL FINDINGS: This report contains findings that require immediate physician review. "
            "Please do not delay medical consultation.",
            danger_style
        ))
        story.append(Spacer(1, 10))
    
    # Footer
    story.append(Spacer(1, 30))
    story.append(Paragraph("— End of Report —", ParagraphStyle(
        'Footer',
        parent=normal_style,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#94a3b8'),
        fontSize=10
    )))
    
    # Build PDF
    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    
    return pdf_bytes