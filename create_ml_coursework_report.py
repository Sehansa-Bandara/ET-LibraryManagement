from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

OUT = r"C:\Users\User\Desktop\ET-LibraryManagement\AuraLib_LK_Machine_Learning_Coursework_Report.docx"

doc = Document()
sec = doc.sections[0]
sec.top_margin = Inches(0.8); sec.bottom_margin = Inches(0.75)
sec.left_margin = Inches(0.85); sec.right_margin = Inches(0.85)

styles = doc.styles
styles['Normal'].font.name = 'Aptos'; styles['Normal']._element.rPr.rFonts.set(qn('w:ascii'), 'Aptos')
styles['Normal'].font.size = Pt(10.5)
styles['Normal'].paragraph_format.space_after = Pt(7)
styles['Normal'].paragraph_format.line_spacing = 1.15
for style_name, size in [('Title', 22), ('Heading 1', 15), ('Heading 2', 12)]:
    s = styles[style_name]; s.font.name = 'Aptos Display'; s._element.rPr.rFonts.set(qn('w:ascii'), 'Aptos Display'); s.font.size = Pt(size); s.font.color.rgb = RGBColor(0, 0, 0)

def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement('w:shd'); shd.set(qn('w:fill'), fill); tcPr.append(shd)

def borders(table):
    tblPr = table._tbl.tblPr
    el = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement(f'w:{edge}'); e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), '4'); e.set(qn('w:color'), 'D9D9D9'); el.append(e)
    tblPr.append(el)

def set_cell(cell, text, bold=False, color=None):
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    p = cell.paragraphs[0]; p.paragraph_format.space_after = Pt(2); p.paragraph_format.space_before = Pt(2)
    r = p.add_run(str(text)); r.bold = bold; r.font.size = Pt(9)
    if color: r.font.color.rgb = RGBColor(*color)

def add_table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers)); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.style = 'Table Grid'; borders(t)
    for i, h in enumerate(headers):
        set_cell(t.rows[0].cells[i], h, True, (255,255,255)); shade(t.rows[0].cells[i], '1F4E78')
    for idx, row in enumerate(rows):
        cells = t.add_row().cells
        for i, value in enumerate(row):
            set_cell(cells[i], value)
            if idx % 2: shade(cells[i], 'F3F7FA')
    if widths:
        for row in t.rows:
            for cell, width in zip(row.cells, widths): cell.width = Inches(width)
    doc.add_paragraph().paragraph_format.space_after = Pt(3)
    return t

def heading(text, level=1):
    p = doc.add_paragraph(text, style=f'Heading {level}')
    p.paragraph_format.space_before = Pt(12 if level == 1 else 8)
    p.paragraph_format.space_after = Pt(5)
    return p

def para(text='', bold_prefix=None):
    p = doc.add_paragraph()
    if bold_prefix and text.startswith(bold_prefix):
        p.add_run(bold_prefix).bold = True; p.add_run(text[len(bold_prefix):])
    else: p.add_run(text)
    return p

def bullets(items):
    for item in items:
        p = doc.add_paragraph(style='List Bullet'); p.add_run(item)

def page_break(): doc.add_page_break()

# Cover page
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before = Pt(130)
r = p.add_run('AuraLib LK'); r.bold = True; r.font.size = Pt(28)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Machine Learning Coursework Report'); r.bold = True; r.font.size = Pt(18)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run('Hybrid Recommendation, Demand Forecasting, Acquisition Intelligence, and Duplicate Detection for a Smart Public Library').italic = True
doc.add_paragraph('')
meta = add_table(['Field', 'Details'], [
    ['Module', 'Machine Learning Course Work'],
    ['Project title', 'AuraLib LK AI Smart Public Library System'],
    ['Technologies', 'React, FastAPI, Firebase Authentication, Cloud Firestore, Python, scikit-learn'],
    ['Student name', '____________________________'],
    ['Student ID', '____________________________'],
    ['Lecturer', '____________________________'],
    ['Submission date', '____________________________'],
], [1.8, 4.7])
page_break()

heading('Abstract')
para('AuraLib LK is a web-based smart public library system that applies machine learning to improve both reader services and librarian decision-making. The system stores catalogue, member, borrowing, settings, and search information in Cloud Firestore, while a FastAPI backend verifies Firebase identity tokens and performs machine-learning operations using scikit-learn. The project implements four ML-enabled functions: a hybrid book recommendation engine, a book-demand forecasting model, a smart acquisition advisor, and a duplicate catalogue detector. The recommendation engine combines content-based filtering using TF-IDF and cosine similarity with collaborative filtering based on similar members\' borrowing histories. A Random Forest Regressor estimates relative lending demand for titles. K-Means clustering groups catalogue searches into topics to identify underserved acquisition needs. Finally, TF-IDF similarity warns librarians when a new catalogue entry resembles an existing title. This report explains the problem, system architecture, data design, algorithms, implementation, evaluation approach, limitations, and future work. The project demonstrates how ML can be integrated with cloud services to create a practical library-management prototype.')

heading('Keywords', 2)
para('Machine learning, recommendation system, collaborative filtering, TF-IDF, cosine similarity, Random Forest, K-Means, Firebase, Firestore, smart library.')

heading('Table of Contents')
for item in ['1. Introduction', '2. Problem Statement and Objectives', '3. System Overview and Architecture', '4. Data Design and Preprocessing', '5. Machine Learning Models', '6. Implementation Details', '7. Evaluation Plan', '8. Results and Demonstration', '9. Limitations and Ethical Considerations', '10. Future Enhancements', '11. Conclusion', 'References', 'Appendix A API Endpoints']:
    para(item)
page_break()

heading('1. Introduction')
para('Public libraries hold valuable collections but often struggle to help members discover appropriate books and to help librarians make data-supported operational decisions. Conventional library-management systems mainly record catalogue and lending transactions. They do not normally learn from search behaviour, borrowing patterns, availability, or similarities between book records. AuraLib LK addresses this gap by integrating machine-learning services into a cloud-backed library application.')
para('The project has two connected goals. The first is to improve the member experience by recommending relevant books. The second is to help librarians manage the collection by forecasting demand, identifying likely duplicate entries, and discovering topics that may require new acquisitions. The work is framed as an applied ML coursework prototype: its outputs are decision-support signals, not fully automated decisions.')

heading('2. Problem Statement and Objectives')
heading('2.1 Problem Statement', 2)
para('Members may not know which books are relevant to their interests, particularly when a catalogue is large. Librarians can also find it difficult to determine which topics require additional books, which titles may be in demand, and whether a proposed catalogue entry duplicates an existing record. Search terms with no results are valuable evidence of unmet demand but are often discarded. These problems motivate the use of ML on library text and activity data.')
heading('2.2 Objectives', 2)
bullets([
    'Develop a cloud-backed web application for books, members, loans, settings, and search activity.',
    'Provide personalised book discovery through a hybrid recommendation approach.',
    'Estimate book demand from lending history and book metadata.',
    'Convert search activity into acquisition suggestions for librarians.',
    'Detect potentially duplicate catalogue records before a new book is saved.',
    'Present ML outputs in a usable member and administrator interface.',
])

heading('3. System Overview and Architecture')
para('AuraLib LK uses a React frontend, a FastAPI backend, Firebase Authentication, and Cloud Firestore. Members and administrators sign in with Firebase Authentication. The client receives a Firebase ID token and includes it in calls to FastAPI. The backend verifies the token with Firebase Admin SDK and enforces role-based access before performing Firestore operations or returning ML results.')
add_table(['Layer', 'Technology', 'Responsibility'], [
    ['Presentation', 'React and CSS', 'Catalogue, member screens, administrator dashboard, ML result views, and rule-based chatbot.'],
    ['Application service', 'Python FastAPI', 'REST endpoints, validation, authentication checks, borrowing workflow, and ML inference.'],
    ['Cloud platform', 'Firebase Auth and Cloud Firestore', 'Identity management and centralised storage for system records.'],
    ['ML library', 'scikit-learn', 'TF-IDF, cosine similarity, K-Means clustering, DictVectorizer, and Random Forest regression.'],
], [1.25, 1.45, 3.8])
para('The chatbot is a rule-based intelligent assistant. It responds to recognised library intents, such as borrowing status, catalogue search, reading paths, hours, rules, and fines, using currently loaded book, borrowing, and settings data. It is not represented as a generative large-language model, and it is separate from the scikit-learn ML models.')
page_break()

heading('4. Data Design and Preprocessing')
para('The application uses document-style records in Firestore. The data is operational: it is generated by normal library activity rather than by a separate training database. This makes the prototype appropriate for a small library, but it also means ML quality depends on the quantity and diversity of live data.')
add_table(['Collection', 'Key fields', 'ML use'], [
    ['books', 'title, author, category, tags, description, rating, copies, publication year', 'Text features, recommendation candidates, duplicate detection, demand features.'],
    ['borrowings', 'memberId, bookId, status, dates', 'Collaborative filtering and historical borrowing count.'],
    ['search_logs', 'query, resultCount, createdAt', 'K-Means topic groups, failed-search analysis, acquisition scores.'],
    ['users', 'role, status, borrowing limit', 'Role authorisation and member context.'],
    ['settings', 'loan duration, fine rate, operating hours', 'Operational configuration used by the application and chatbot.'],
], [1.05, 2.55, 2.9])
heading('4.1 Preprocessing', 2)
para('For book-text models, the system combines title, author, category, tags, and description into one text representation. Tags are normalised into a list even when entered as a comma-separated string. Text is transformed by TF-IDF, which assigns a higher weight to terms that are important to a document but less common across the full corpus. Search queries are lowercased and grouped by frequency before topic clustering. For demand prediction, categorical and numerical book attributes are converted into feature vectors using DictVectorizer.')

heading('5. Machine Learning Models')
heading('5.1 Hybrid Recommendation Engine', 2)
para('The recommendation engine selects available books that the current member has not already borrowed. It calculates a content score from the similarity between the member profile and each candidate book. The profile combines declared interests with text from previously borrowed books. Cosine similarity compares TF-IDF vectors, where a value closer to 1 indicates stronger directional similarity.')
para('The system also calculates a collaborative score. It first creates a set of books for each member from approved, returned, and overdue records. For every other member, it calculates Jaccard similarity between their book set and the current member\'s book set. Books read by similar members but not by the current member receive a score. The final ranking is based on the following prototype weighting:')
para('Hybrid score = 0.60 x content score + 0.40 x collaborative score + small quality adjustment.')
para('The quality adjustment uses the book rating only as a small cold-start tie-breaker. The interface displays both the content contribution and the similar-reader contribution to make the recommendation more explainable.')

heading('5.2 Book Demand Forecasting', 2)
para('The demand model uses Random Forest Regressor to estimate a relative monthly borrowing level per title. Features include category, rating, publication year, total copies, availability rate, description length, and number of tags. The target is the historical number of approved, returned, or overdue borrowing events for a title. The prediction is then labelled Low, Medium, or High demand using project-defined thresholds.')
para('When the catalogue contains fewer than three books or the lending targets do not vary, a Random Forest model cannot learn a meaningful relationship. In this cold-start situation, AuraLib LK returns a transparent estimate based on existing borrowing count and rating instead of claiming a trained prediction.')

heading('5.3 Smart Book Acquisition Advisor', 2)
para('The acquisition advisor is designed to support collection-development decisions. It receives logged catalogue searches, groups related unique queries using K-Means clustering, and treats the most frequent query in each cluster as a representative topic. It then compares topic demand with matching catalogue titles, available copies, failed searches, and borrowing activity.')
para('A demand score is calculated as:')
para('Demand score = 2 x searches + 3 x failed searches + related historical loans - related available copies.')
para('This score is a transparent decision-support rule applied after clustering; it is not presented as a probability. The dashboard marks each suggestion as Low, Medium, or High priority and provides a plain-language recommendation, such as acquiring more titles on a topic with repeated no-result searches.')

heading('5.4 Duplicate Catalogue Detector', 2)
para('Before an administrator saves a new title, the duplicate detector builds TF-IDF vectors from the proposed title, author, and description alongside existing catalogue records. Cosine similarity identifies related records. A similarity score of 62 percent or above, or an exact title match after case normalisation, is returned as a potential duplicate. The librarian retains control and can confirm that the new entry is a valid separate edition.')
page_break()

heading('6. Implementation Details')
para('The FastAPI backend contains the ML functions in a dedicated recommendations module. The recommendation endpoint is restricted to authenticated members. Demand prediction, acquisition advice, and duplicate checking are administrator-only endpoints. The public search-log endpoint records only a query, result count, and server timestamp; it does not require storing a user identity for acquisition analysis.')
add_table(['Endpoint', 'Access', 'Purpose'], [
    ['POST /recommendations', 'Authenticated user', 'Returns hybrid recommendations with explanation fields.'],
    ['GET /admin/demand-predictions', 'Administrator', 'Returns per-title demand estimates and model state.'],
    ['POST /search-logs', 'Public', 'Records a settled catalogue search and number of matches.'],
    ['GET /admin/acquisition-advice', 'Administrator', 'Returns clustered search topics and purchase suggestions.'],
    ['POST /admin/books/duplicate-check', 'Administrator', 'Returns likely duplicate entries before create.'],
], [2.35, 1.3, 2.85])
para('In the frontend, catalogue searches are logged after a short delay to avoid recording a request for every keystroke. The recommendation page shows hybrid-match, content, and similar-reader scores. The admin dashboard displays top demand forecasts and acquisition advice. The book-entry modal checks for potential duplicates before it submits a create request.')

heading('7. Evaluation Plan')
para('The current coursework implementation should be evaluated with actual Firestore records after data is collected. No fabricated accuracy or precision values should be reported. The following evaluation plan provides measurable evidence for a final submission.')
add_table(['Feature', 'Evaluation measure', 'How to collect evidence'], [
    ['Recommendation engine', 'Precision at K, click or borrow rate', 'Ask test members to rate the relevance of top 5 recommendations; compare relevant items to total shown.'],
    ['Collaborative filtering', 'Coverage and cold-start behaviour', 'Record how many members receive a non-zero similar-reader score; document fallback for new users.'],
    ['Demand forecasting', 'MAE or RMSE', 'Train on older lending records and compare predictions with later observed borrow counts.'],
    ['Acquisition advisor', 'Failed-search reduction', 'Add suggested titles and compare no-result search rate before and after acquisition.'],
    ['Duplicate detector', 'Precision and recall', 'Prepare labelled pairs of duplicate and non-duplicate titles; record correct warnings and missed duplicates.'],
], [1.45, 1.7, 3.35])
heading('7.1 Suggested Demonstration Dataset', 2)
bullets([
    'Create at least 20 to 30 catalogue entries across several categories.',
    'Create at least 5 member accounts and 40 or more borrowing records with overlapping interests.',
    'Perform repeated searches for topics that are absent or unavailable, such as robotics or cybersecurity.',
    'Add one deliberately similar book record to demonstrate the duplicate warning.',
    'Capture screenshots of the recommendation page, demand cards, acquisition advisor, and duplicate warning for the appendix.',
])

heading('8. Results and Demonstration')
para('The prototype produces operational ML outputs when appropriate data is available. A member can enter interests on the recommendation page and receive ranked available books. If several members have overlapping lending histories, collaborative scores become non-zero and influence rankings. Administrators can see demand estimates next to catalogue records, view a summary of high-priority predicted demand, and inspect acquisition suggestions generated from search logs.')
para('The most important interpretation is that the ML components are data-dependent. A newly deployed Firestore project with few books, loans, or searches will show cold-start outputs or no acquisition suggestions. This is expected behaviour and should be explained as a limitation of sparse data, rather than hidden from users.')

heading('9. Limitations and Ethical Considerations')
heading('9.1 Technical Limitations', 2)
bullets([
    'Demand prediction is trained on a small operational dataset and should be viewed as a prioritisation aid, not a guaranteed forecast.',
    'Collaborative filtering requires overlapping borrowing histories and is weak for new members or new books.',
    'Search clustering quality depends on sufficient, meaningful search terms and can be affected by spelling variations or very short queries.',
    'The duplicate threshold is heuristic and may produce false positives for books on similar subjects.',
    'The rule-based chatbot only handles recognised intents; it does not reason freely like a generative LLM.',
])
heading('9.2 Privacy and Responsible Use', 2)
para('The system should collect the minimum information needed for its purpose. Search logs for acquisition analysis store a query and result count, not a member identifier. Recommendations should not be used to restrict a member\'s reading choices. Acquisition and demand outputs are advisory: a librarian should review cost, collection policy, cultural relevance, and community needs before acting. Firebase service-account credentials must remain private and must not be committed to source control.')

heading('10. Future Enhancements')
bullets([
    'Use time-aware demand forecasting with monthly loan counts once a larger history is available.',
    'Add natural-language processing for spelling correction, Sinhala and Tamil search support, and semantic search.',
    'Collect optional member ratings to strengthen collaborative filtering.',
    'Deploy scheduled model evaluation and drift monitoring to detect declining prediction quality.',
    'Provide dashboards showing evaluation metrics such as Precision at K, MAE, and failed-search reduction.',
    'Replace or extend the rule-based chatbot with a securely controlled retrieval-augmented language-model assistant if institutional policy and budget permit.',
])

heading('11. Conclusion')
para('AuraLib LK demonstrates a practical application of machine learning in a public-library setting. Instead of limiting ML to a single recommendation feature, the system combines personalised discovery with operational intelligence. The hybrid recommendation engine supports readers, while demand forecasting, search-driven acquisition advice, and duplicate detection support librarians. Firebase Authentication and Cloud Firestore provide the cloud foundation needed to centralise records and make these features available through a web application. The project is a suitable ML coursework prototype because each model has a clear data source, algorithm, output, and evaluation path.')

heading('References')
refs = [
    'Aggarwal, C. C. (2016). Recommender Systems: The Textbook. Springer.',
    'Breiman, L. (2001). Random Forests. Machine Learning, 45, 5-32.',
    'Manning, C. D., Raghavan, P., and Schutze, H. (2008). Introduction to Information Retrieval. Cambridge University Press.',
    'MacQueen, J. (1967). Some Methods for Classification and Analysis of Multivariate Observations. Proceedings of the Fifth Berkeley Symposium on Mathematical Statistics and Probability.',
    'Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, 12, 2825-2830.',
    'Firebase. (2026). Firebase Authentication and Cloud Firestore Documentation. https://firebase.google.com/docs',
]
for ref in refs: para(ref)

heading('Appendix A API Endpoints')
add_table(['Endpoint', 'Method', 'Description'], [
    ['/books', 'GET / POST', 'Public catalogue retrieval and administrator book creation.'],
    ['/borrowings', 'GET / POST', 'Member loan records and borrowing requests.'],
    ['/recommendations', 'POST', 'Hybrid recommendation results.'],
    ['/admin/demand-predictions', 'GET', 'Random Forest demand output.'],
    ['/admin/acquisition-advice', 'GET', 'K-Means search-topic acquisition suggestions.'],
    ['/admin/books/duplicate-check', 'POST', 'Potential duplicate detection.'],
    ['/search-logs', 'POST', 'Search query and result-count telemetry.'],
], [2.3, 1.1, 3.1])

# footer with page field
for section in doc.sections:
    footer = section.footer.paragraphs[0]; footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run('AuraLib LK Machine Learning Coursework Report | ')
    fld = OxmlElement('w:fldSimple'); fld.set(qn('w:instr'), 'PAGE'); footer._p.append(fld)

doc.core_properties.title = 'AuraLib LK Machine Learning Coursework Report'
doc.core_properties.author = 'AuraLib LK Project Team'
doc.save(OUT)
print(OUT)
