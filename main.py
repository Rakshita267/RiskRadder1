
import customtkinter as ctk
from tkinter import filedialog, messagebox
import os

from document_reader import read_document
from preprocessing import split_clauses
from analyzer import analyze_clause
from risk_score import calculate_risk_score
from report_generator import generate_report


# COLOUR THEME
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

NAVY = "#142B4A"
BLUE = "#2563EB"
LIGHT_BG = "#F1F5F9"
WHITE = "#FFFFFF"
TEXT = "#263449"


# MAIN WINDOW
app = ctk.CTk()
app.title("RiskRadder - Terms and Conditions Risk Analyzer")
app.geometry("1100x850")
app.minsize(800, 650)
app.configure(fg_color=LIGHT_BG)

selected_file = None
analysis_results = []


# SCROLLABLE MAIN AREA
main_frame = ctk.CTkScrollableFrame(
    app,
    fg_color=LIGHT_BG,
    scrollbar_button_color=BLUE
)
main_frame.pack(fill="both", expand=True, padx=15, pady=15)


# HEADER
header = ctk.CTkFrame(
    main_frame,
    fg_color=NAVY,
    corner_radius=15,
    height=125
)
header.pack(fill="x", pady=(0, 20))
header.pack_propagate(False)

title = ctk.CTkLabel(
    header,
    text="RiskRadder",
    font=("Arial", 32, "bold"),
    text_color=WHITE
)
title.pack(pady=(20, 5))

subtitle = ctk.CTkLabel(
    header,
    text="AI-Powered Terms and Conditions Risk Analyzer",
    font=("Arial", 15),
    text_color="#DCE8F8"
)
subtitle.pack()


# INPUT CARD
input_card = ctk.CTkFrame(
    main_frame,
    fg_color=WHITE,
    corner_radius=15
)
input_card.pack(fill="x", pady=10, padx=5)

input_title = ctk.CTkLabel(
    input_card,
    text="Document Analysis",
    font=("Arial", 21, "bold"),
    text_color=NAVY
)
input_title.pack(anchor="w", padx=20, pady=(18, 10))


# UPLOAD FUNCTION
def upload_document():
    global selected_file

    file_path = filedialog.askopenfilename(
        filetypes=[
            ("Supported Documents", "*.pdf *.docx *.txt"),
            ("PDF Files", "*.pdf"),
            ("Word Files", "*.docx"),
            ("Text Files", "*.txt")
        ]
    )

    if file_path:
        try:
            text = read_document(file_path)

            text_box.delete("1.0", "end")
            text_box.insert("1.0", text)

            selected_file = file_path

            file_label.configure(
                text="Uploaded: " + os.path.basename(file_path)
            )

        except Exception as e:
            messagebox.showerror("File Error", str(e))


upload_button = ctk.CTkButton(
    input_card,
    text="Upload PDF / DOCX / TXT",
    command=upload_document,
    fg_color=BLUE,
    hover_color=NAVY,
    height=40,
    width=240,
    font=("Arial", 14, "bold")
)
upload_button.pack(pady=10)

file_label = ctk.CTkLabel(
    input_card,
    text="No document selected",
    text_color="#64748B"
)
file_label.pack(pady=5)

text_box = ctk.CTkTextbox(
    input_card,
    height=180,
    fg_color="#F8FAFC",
    text_color=TEXT,
    border_color="#CBD5E1",
    border_width=1,
    corner_radius=10,
    font=("Arial", 13)
)
text_box.pack(fill="x", padx=20, pady=15)


# RESULTS CARD
result_card = ctk.CTkFrame(
    main_frame,
    fg_color=WHITE,
    corner_radius=15
)
result_card.pack(fill="x", pady=15, padx=5)

result_title = ctk.CTkLabel(
    result_card,
    text="Analysis Results",
    font=("Arial", 21, "bold"),
    text_color=NAVY
)
result_title.pack(anchor="w", padx=20, pady=15)


# RISK SCORE DISPLAY
score_label = ctk.CTkLabel(
    result_card,
    text="Overall Risk Score: Not Analyzed",
    font=("Arial", 18, "bold"),
    text_color=BLUE
)
score_label.pack(anchor="w", padx=20, pady=10)


result_box = ctk.CTkTextbox(
    result_card,
    height=280,
    fg_color="#F8FAFC",
    text_color=TEXT,
    border_color="#CBD5E1",
    border_width=1,
    corner_radius=10,
    font=("Arial", 13)
)
result_box.pack(fill="x", padx=20, pady=10)


# ANALYZE FUNCTION
def analyze_document():

    global analysis_results

    text = text_box.get("1.0", "end").strip()

    if not text:
        messagebox.showwarning(
            "Input Required",
            "Please paste or upload Terms and Conditions."
        )
        return

    try:
        clauses = split_clauses(text)

        if not clauses:
            messagebox.showwarning(
                "No Clauses",
                "No readable clauses were found."
            )
            return

        analysis_results = []

        for clause in clauses:

            category, severity, recommendation = analyze_clause(clause)

            analysis_results.append(
                (clause, category, severity, recommendation)
            )

        score_input = [
            (category, severity, recommendation)
            for clause, category, severity, recommendation
            in analysis_results
        ]

        risk_score = calculate_risk_score(score_input)

        score_label.configure(
            text=f"Overall Risk Score: {risk_score}%",
            text_color="#DC2626" if risk_score >= 70
            else "#D97706" if risk_score >= 40
            else "#16A34A"
        )

        result_box.delete("1.0", "end")

        for clause, category, severity, recommendation in analysis_results:

            result_box.insert("end", f"CLAUSE: {clause}\n")
            result_box.insert("end", f"CATEGORY: {category}\n")
            result_box.insert("end", f"SEVERITY: {severity}\n")
            result_box.insert("end", f"RECOMMENDATION: {recommendation}\n")
            result_box.insert("end", "-" * 65 + "\n\n")

        messagebox.showinfo(
            "Analysis Complete",
            "Terms and Conditions analyzed successfully!"
        )

    except Exception as e:
        messagebox.showerror("Analysis Error", str(e))


# ANALYZE BUTTON
analyze_button = ctk.CTkButton(
    main_frame,
    text="ANALYZE TERMS AND CONDITIONS",
    command=analyze_document,
    height=48,
    fg_color=BLUE,
    hover_color=NAVY,
    font=("Arial", 15, "bold"),
    corner_radius=10
)
analyze_button.pack(fill="x", padx=5, pady=10)


# PDF REPORT FUNCTION
def create_report():

    if not analysis_results:
        messagebox.showwarning(
            "No Results",
            "Please analyze a document first."
        )
        return

    score_input = [
        (category, severity, recommendation)
        for clause, category, severity, recommendation
        in analysis_results
    ]

    risk_score = calculate_risk_score(score_input)

    generate_report(analysis_results, risk_score)


# PDF BUTTON
report_button = ctk.CTkButton(
    main_frame,
    text="GENERATE PDF REPORT",
    command=create_report,
    height=45,
    fg_color=NAVY,
    hover_color=BLUE,
    font=("Arial", 15, "bold"),
    corner_radius=10
)
report_button.pack(fill="x", padx=5, pady=10)


# FOOTER
footer = ctk.CTkLabel(
    main_frame,
    text="RiskRadder | AI-Based Risk Analysis System",
    font=("Arial", 12),
    text_color="#64748B"
)
footer.pack(pady=15)


# START APPLICATION
app.mainloop()
