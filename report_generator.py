from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from tkinter import filedialog


def generate_report(results, risk_score):

    file_path = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("PDF Files", "*.pdf")],
        title="Save RiskRadder Report"
    )

    if not file_path:
        return

    pdf = canvas.Canvas(file_path, pagesize=A4)

    width, height = A4
    y = height - 50

    # Report heading
    pdf.setFont("Helvetica-Bold", 22)
    pdf.drawString(50, y, "RiskRadder Analysis Report")

    y -= 40

    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, y, f"Overall Risk Score: {risk_score}%")

    y -= 40

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, y, "Clause Analysis")

    y -= 30

    for clause, category, severity, recommendation in results:

        if y < 100:
            pdf.showPage()
            y = height - 50

        pdf.setFont("Helvetica-Bold", 11)
        pdf.drawString(50, y, f"Category: {category}")

        y -= 20

        pdf.setFont("Helvetica", 10)
        pdf.drawString(50, y, f"Severity: {severity}")

        y -= 20

        pdf.drawString(50, y, "Clause:")

        y -= 15

        words = clause.split()
        line = ""

        for word in words:
            if len(line + word) > 85:
                pdf.drawString(60, y, line)
                y -= 15
                line = word + " "
            else:
                line += word + " "

        if line:
            pdf.drawString(60, y, line)

        y -= 20

        pdf.drawString(50, y, "Recommendation:")

        y -= 15

        pdf.drawString(60, y, recommendation)

        y -= 35

    pdf.save()

    print("PDF Report Generated Successfully!")