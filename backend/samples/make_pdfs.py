"""Generate realistic pharmaceutical customer-complaint PDFs for demoing the
AIVOA Copilot's document-upload workflow.  Run:  python make_pdfs.py
"""
from fpdf import FPDF
from fpdf.enums import XPos, YPos

BRAND = (37, 99, 235)  # brand blue
GREY = (100, 116, 139)


class ComplaintPDF(FPDF):
    def header(self):
        self.set_fill_color(*BRAND)
        self.rect(0, 0, 210, 18, "F")
        self.set_xy(12, 5)
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(255, 255, 255)
        self.cell(0, 8, self.title, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(10)
        self.set_text_color(0, 0, 0)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(*GREY)
        self.cell(0, 10, "Fictional demo document - AIVOA Complaint Management System",
                  align="C")


def field_table(pdf: FPDF, rows: list[tuple[str, str]]):
    for label, value in rows:
        pdf.set_x(12)
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(*GREY)
        pdf.cell(52, 8, label, new_x=XPos.RIGHT, new_y=YPos.TOP)
        pdf.set_font("Helvetica", "", 11)
        pdf.set_text_color(20, 20, 20)
        pdf.multi_cell(0, 8, value, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(2)


def section(pdf: FPDF, heading: str):
    pdf.ln(2)
    pdf.set_x(12)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(*BRAND)
    pdf.cell(0, 7, heading.upper(), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_draw_color(*BRAND)
    pdf.set_line_width(0.4)
    y = pdf.get_y()
    pdf.line(12, y, 90, y)
    pdf.ln(2)
    pdf.set_text_color(0, 0, 0)


def body(pdf: FPDF, text: str):
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(30, 30, 30)
    pdf.multi_cell(0, 6, text)
    pdf.ln(1)


# ── 1. Foreign-matter complaint report ──
def build_foreign_matter():
    pdf = ComplaintPDF()
    pdf.title = "Zenith Life Sciences  -  Customer Complaint Report"
    pdf.set_left_margin(12)
    pdf.set_right_margin(12)
    pdf.add_page()

    section(pdf, "Complaint Reference")
    field_table(pdf, [("Reference No.", "CC-2026-00154"),
                      ("Date Received", "18 July 2026"),
                      ("Complaint Source", "Email")])

    section(pdf, "Complainant / Customer")
    field_table(pdf, [("Complainant", "ABC Formulations Ltd."),
                      ("Contact", "quality@abcformulations.com")])

    section(pdf, "Product & Batch")
    field_table(pdf, [("Product", "Metformin Hydrochloride API"),
                      ("Grade", "IP/BP"),
                      ("Batch / Lot No.", "MFH260712A"),
                      ("Manufacturing Date", "25 June 2026"),
                      ("Affected Quantity", "25 kg (1 HDPE Drum)")])

    section(pdf, "Description of Issue")
    body(pdf,
         "ABC Formulations Ltd. reported multiple dark foreign particles observed "
         "inside one sealed HDPE drum of Metformin Hydrochloride API during incoming "
         "quality inspection. The drum had no visible external damage and the "
         "tamper-evident seal was intact. The material has been quarantined pending "
         "investigation.")

    section(pdf, "Requested Action")
    body(pdf,
         "Laboratory investigation of the foreign matter and review of manufacturing "
         "and packaging controls. Assess whether adjacent drums from the same batch "
         "are impacted.")

    pdf.output("complaint_foreign_matter_report.pdf")


# ── 2. Discoloration complaint email ──
def build_discoloration():
    pdf = ComplaintPDF()
    pdf.title = "Apollo Pharmacy  -  Product Quality Complaint"
    pdf.set_left_margin(12)
    pdf.set_right_margin(12)
    pdf.add_page()

    section(pdf, "Email")
    field_table(pdf, [("From", "quality@apollopharmacy.com"),
                      ("To", "complaints@aivoa-pharma.com"),
                      ("Subject", "Discolored Amoxicillin capsules - please log"),
                      ("Date", "20 July 2026")])

    section(pdf, "Message")
    body(pdf,
         "Hello,\n\nApollo Pharmacy would like to log a formal complaint. Several "
         "customers returned strips of Amoxicillin Capsules 500 mg after noticing the "
         "capsules had visibly discolored (yellow-brown patches) inside an otherwise "
         "sealed bottle.\n")

    section(pdf, "Product Details")
    field_table(pdf, [("Product", "Amoxicillin Capsules"),
                      ("Strength", "500 mg"),
                      ("Batch Number", "AMX240602"),
                      ("Manufacturing Date", "March 2026"),
                      ("Expiry Date", "February 2028"),
                      ("Affected Quantity", "approximately 12 capsules")])

    section(pdf, "Notes")
    body(pdf,
         "No adverse events have been reported. We are requesting an investigation and "
         "replacement of the affected stock. Please log this complaint.\n\n"
         "Regards,\nApollo Pharmacy Quality Desk")

    pdf.output("complaint_discoloration_email.pdf")


# ── 3. Broken/packaging complaint (extra variety) ──
def build_packaging():
    pdf = ComplaintPDF()
    pdf.title = "Sunrise Hospital  -  Complaint Notification"
    pdf.set_left_margin(12)
    pdf.set_right_margin(12)
    pdf.add_page()

    section(pdf, "Complaint")
    field_table(pdf, [("Complainant", "Sunrise Hospital"),
                      ("Complaint Source", "Hospital"),
                      ("Date", "15 July 2026")])

    section(pdf, "Product & Batch")
    field_table(pdf, [("Product", "Ondansetron Injection"),
                      ("Strength", "2 mg/ml"),
                      ("Batch / Lot No.", "OND231277"),
                      ("Manufacturing Date", "12 December 2023"),
                      ("Expiry Date", "11 December 2025"),
                      ("Affected Quantity", "15 vials (1 carton)")])

    section(pdf, "Description of Issue")
    body(pdf,
         "Sunrise Hospital reported that several glass vials of Ondansetron Injection "
         "2 mg/ml were cracked and leaking on arrival. The secondary carton appeared "
         "crushed, suggesting a packaging or transit issue. No product from this batch "
         "has been administered. Please advise on replacement and whether the remainder "
         "of the batch is affected.")

    pdf.output("complaint_packaging_damage.pdf")


if __name__ == "__main__":
    build_foreign_matter()
    build_discoloration()
    build_packaging()
    print("Generated 3 complaint PDFs.")
