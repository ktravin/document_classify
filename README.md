# Document Classification Intelligence Utility

## 1. Overview

The Document Classification Intelligence Utility is a lightweight, Python-based solution designed to identify, explain and validate the sensitivity classification of documents by processing their binary streams.

The utility extracts existing Microsoft Information Protection (MIP/MSIP) sensitivity labels from embedded document metadata and independently analyses document content using configurable classification rules.

It provides visibility into the assigned classification, recommended classification, reasons for classification and potential classification discrepancies.

The solution operates locally without requiring external APIs, cloud services, Generative AI or Microsoft Office installation.

## 2. Objectives

- Automatically identify the existing sensitivity classification of documents.
- Read and process documents directly from binary streams.
- Extract Microsoft Purview sensitivity label metadata.
- Independently analyse document content for sensitive information.
- Provide explainable classification results.
- Identify potential discrepancies between assigned and recommended classifications.
- Enable integration with enterprise applications and document upload workflows.
- Support data protection, information security and data leakage prevention initiatives.
- Minimize the need for manual document classification reviews.

## 3. Key Features

| Feature | Description |
|---|---|
| Binary stream processing | Processes documents directly from bytes or binary streams |
| Automatic format detection | Identifies document format using binary signatures and internal structure |
| Metadata extraction | Extracts embedded Microsoft sensitivity label properties |
| Classification identification | Retrieves the existing assigned classification |
| Content analysis | Detects sensitive information using configurable regex and keyword rules |
| Explainable classification | Provides reasons and supporting content indicators |
| Classification validation | Compares assigned and recommended classifications |
| Mismatch detection | Identifies potential classification inconsistencies |
| In-memory processing | Does not create temporary document files |
| Structured output | Returns classification results in JSON format |
| Local execution | Does not transmit documents to external services |
| Error handling | Handles unsupported, protected and unreadable documents |
| Configurable policies | Supports enterprise-specific classification rules and label GUID mappings |

## 4. Supported Document Formats

| Document format | Extension | Metadata extraction | Content analysis |
|---|---|---|---|
| Microsoft Word | .docx | Supported | Supported |
| Microsoft Excel | .xlsx | Supported | Supported |
| Microsoft PowerPoint | .pptx | Supported | Supported |
| Portable Document Format | .pdf | Supported | Supported |
| Legacy Microsoft Office | .doc, .xls, .ppt | Review required | Not supported |
| Encrypted Office documents | OLE container | Review required | Not supported |
| Password-protected PDF | .pdf | Review required | Not supported |
| Scanned documents | .pdf | Where available | OCR not supported |

Content extraction is limited to supported text-bearing document elements.

## 5. Classification Types

The utility recognizes assigned classification names from embedded metadata and uses the following illustrative categories for content-based classification.

### Public

Information approved for public distribution.

Examples:

- Published annual reports
- Public announcements
- Marketing materials
- Public product information

Public classification can be retrieved from embedded metadata but is not automatically inferred through content analysis.

### Internal

Information intended for internal organizational use.

Examples:

- Engineering release schedules
- Regression testing procedures
- Internal operational processes
- Peer review guidelines
- Change approval procedures

### Internal PII

Information containing indicators of Personally Identifiable Information (PII) or customer identity-related data.

Examples:

- Email addresses
- Customer names and identity field headings
- Potential Singapore NRIC or FIN numbers
- Potential Indian PAN numbers
- Passport number fields
- Bank account number fields

### Confidential

Sensitive business information requiring controlled access and distribution.

Examples:

- Financial projections
- Investment plans
- Technology budgets
- Draft business strategies
- Investment scenarios

### Restricted

Highly sensitive information requiring stringent security controls.

Examples:

- Passwords
- API keys
- Client secrets
- Private encryption keys

### Unknown

The classification cannot be reliably determined from the available metadata or configured content rules.

An Unknown classification must not be interpreted as Public or safe for distribution.

## 6. Solution Architecture

```mermaid
flowchart TD
    A[Document Upload or File Input] --> B[Binary Stream Reader]
    B --> C[Document Format Detection]
    C --> D[Metadata Extraction Engine]
    C --> E[Content Extraction Engine]
    D --> F[MSIP Sensitivity Label Resolver]
    E --> G[Rule-Based Content Analysis]
    F --> H[Assigned Classification]
    G --> I[Recommended Classification]
    H --> J[Classification Validation Engine]
    I --> J
    J --> K[Explainable JSON Classification Report]
```

### Processing Workflow

1. Receive the document as a binary stream or bytes.
2. Validate the document size.
3. Identify the document format using binary signatures.
4. Extract embedded sensitivity label metadata.
5. Identify active sensitivity labels.
6. Resolve the classification name using metadata or configured label GUID mappings.
7. Extract supported document text.
8. Apply sensitive information detection rules.
9. Determine the recommended classification.
10. Compare assigned and recommended classifications.
11. Generate a structured classification report.

## 7. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| zipfile | Read Microsoft Office ZIP-based document containers |
| io | In-memory binary stream processing |
| defusedxml | Secure XML parsing |
| PyMuPDF | PDF metadata and text extraction |
| re | Regular expression-based information detection |
| json | Structured classification report generation |
| pathlib | File path handling |
| sys | Command-line argument processing |
| Streamlit | Optional document upload and visualization interface |

The core utility does not use machine learning, Generative AI, Microsoft Presidio or Microsoft Information Protection SDK.

Classification is determined through embedded metadata extraction and deterministic rule-based content analysis.

## 8. Project Structure

```text
document_classify/
├── document_classifier_v2.py
├── requirements.txt
├── README.md
├── app.py                       # Optional Streamlit UI
├── .venv/                       # Python virtual environment
└── documents/
    ├── Confidential.docx
    ├── Internal.docx
    └── Internal_PII.docx
```

## 9. Prerequisites

- Python 3.10 or later recommended
- Python package manager (pip)
- VS Code or any Python-compatible IDE
- macOS, Windows or Linux
- Sample documents containing sensitivity labels

Microsoft Office installation is not required.

## 10. Installation and Setup

### Step 1: Create the project directory

```bash
mkdir document_classify
cd document_classify
```

### Step 2: Verify Python installation

```bash
python3 --version
```

### Step 3: Create a virtual environment

```bash
python3 -m venv .venv
```

### Step 4: Activate the virtual environment

macOS / Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 5: Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install pymupdf defusedxml
```

For the optional Streamlit interface:

```bash
python -m pip install streamlit
```

Alternatively, create a requirements.txt file containing:

```text
pymupdf
defusedxml
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## 11. Execution

### Command-Line Execution

Execute the utility by passing the document path as an argument.

```bash
python document_classifier_v2.py documents/Confidential.docx
```

### Internal Document

```bash
python document_classifier_v2.py documents/Internal.docx
```

### Internal PII Document

```bash
python document_classifier_v2.py documents/Internal_PII.docx
```

### Excel Document

```bash
python document_classifier_v2.py documents/Sample.xlsx
```

### PowerPoint Document

```bash
python document_classifier_v2.py documents/Sample.pptx
```

### PDF Document

```bash
python document_classifier_v2.py documents/Sample.pdf
```

### Save the Classification Report

```bash
python document_classifier_v2.py documents/Confidential.docx > classification_report.json
```

## 12. Programmatic Integration

The utility exposes the following reusable Python function:

```python
classify_document(stream, filename="uploaded_document")
```

The function accepts document bytes or a readable binary stream and returns a Python dictionary containing classification results.

### Processing a Binary File Stream

```python
import json

from document_classifier_v2 import classify_document

with open("documents/Confidential.docx", "rb") as stream:

    result = classify_document(
        stream,
        filename="Confidential.docx"
    )

print(json.dumps(result, indent=4))
```

### Processing Document Bytes

```python
from document_classifier_v2 import classify_document

with open("documents/Internal.docx", "rb") as file:
    document_bytes = file.read()

result = classify_document(
    document_bytes,
    filename="Internal.docx"
)

print(result["classification"])
print(result["classification_reason"])
print(result["recommended_classification"])
print(result["content_reason"])
```

### Processing an In-Memory Binary Stream

```python
from io import BytesIO
from document_classifier_v2 import classify_document

with open("documents/Internal_PII.docx", "rb") as file:
    document_bytes = file.read()

binary_stream = BytesIO(document_bytes)

result = classify_document(
    binary_stream,
    filename="Internal_PII.docx"
)

print(result)
```

## 13. Microsoft Sensitivity Label Extraction

Microsoft Office documents use ZIP-based containers containing multiple XML files.

The utility inspects the following classification-related metadata files when available:

```text
docProps/custom.xml
docMetadata/LabelInfo.xml
```

For PDF documents, the utility inspects embedded XMP metadata.

Typical Microsoft sensitivity label properties include:

```text
MSIP_Label_<GUID>_Name
MSIP_Label_<GUID>_Enabled
MSIP_Label_<GUID>_SiteId
MSIP_Label_<GUID>_SetDate
MSIP_Label_<GUID>_Method
```

Example metadata:

```text
Name: Confidential
Enabled: true
Method: Standard
```

The utility identifies active labels using the Enabled property and resolves their classification names.

If multiple active labels or ambiguous label states are detected, the document is flagged for review.

## 14. Enterprise Classification Configuration

Some documents may contain sensitivity label GUIDs without corresponding display names.

The LABEL_MAP configuration can be populated with organization-approved label identifiers.

```python
LABEL_MAP = {
    "actual-public-guid": "Public",
    "actual-internal-guid": "Internal",
    "actual-internal-pii-guid": "Internal PII",
    "actual-confidential-guid": "Confidential",
    "actual-restricted-guid": "Restricted"
}
```

Replace the placeholder values with actual lowercase GUIDs obtained from the organization's Microsoft Purview administrator.

The configured mapping takes precedence over the embedded label name when resolving a classification.

## 15. Content-Based Classification Rules

The utility independently analyses document content using configurable regular expressions and keyword patterns.

| Detection category | Classification |
|---|---|
| Potential passwords and credentials | Restricted |
| API keys and client secrets | Restricted |
| Private encryption keys | Restricted |
| Email address patterns | Internal PII |
| Potential NRIC and PAN identifiers | Internal PII |
| Customer identity and account field headings | Internal PII |
| Investment plans and budgets | Confidential |
| Financial projections | Confidential |
| Draft strategy | Confidential |
| Engineering release planning | Internal |
| Regression testing | Internal |
| Peer review and change approval | Internal |

These rules are defined in the RULES configuration within document_classifier_v2.py.

Each rule consists of:

- Recommended classification
- Human-readable detection reason
- Regular expression pattern

Example:

```python
(
    "Internal PII",
    "Email address patterns",
    r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"
)
```

Rules are evaluated using case-insensitive matching.

The classification report contains the number of matching occurrences without exposing the actual matched sensitive values.

## 16. Classification Decision Logic

The recommended classification is determined using the following decision logic:

1. Restricted indicators take precedence over other detected categories.
2. If both Confidential and Internal PII indicators are detected, the recommended classification is REVIEW_REQUIRED.
3. Otherwise, the utility selects the detected category from Confidential, Internal PII or Internal.
4. If no configured indicators are detected, the recommended classification remains UNKNOWN.

Confidential and Internal PII are treated as distinct categories rather than assuming a universal hierarchy between them.

The decision logic must be aligned with the organization's approved information classification policy before production deployment.

## 17. Explainable Classification Output

The utility returns separate attributes for the assigned classification and content-based recommendation.

### Assigned Classification

The classification declared by the active embedded sensitivity label.

### Recommended Classification

The classification independently recommended by the rule-based content analysis engine.

### Classification Reason

Explains how the assigned classification was determined from embedded metadata.

### Content Reason

Explains which sensitive information indicators were detected during content analysis.

### Validation

Indicates whether the assigned classification and detected content indicators are consistent or require further review.

The original document owner's rationale for assigning a sensitivity label cannot be determined solely from embedded metadata.

## 18. Sample JSON Response

The following is an illustrative response for an Internal PII document.

```json
{
    "filename": "Internal_PII.docx",
    "format": "DOCX",
    "classification": "Internal PII",
    "status": "LABEL_FOUND",
    "assigned_classification": "Internal PII",
    "recommended_classification": "Internal PII",
    "classification_source": "EMBEDDED_MSIP_METADATA",
    "classification_reason": "An active embedded sensitivity label declares Internal PII. The original owner's rationale and label authenticity are not verified.",
    "content_reason": "Email address patterns; Customer identity or account field headings",
    "content_analysis_status": "PARTIAL_RULE_BASED_SCAN",
    "validation": "INDICATORS_CONSISTENT",
    "content_findings": [
        {
            "classification": "Internal PII",
            "reason": "Email address patterns",
            "matches": 5
        },
        {
            "classification": "Internal PII",
            "reason": "Customer identity or account field headings",
            "matches": 2
        }
    ]
}
```

The complete response also includes the extracted sensitivity label metadata in the labels attribute. Match counts above are illustrative.

## 19. Response Attributes

| Attribute | Description |
|---|---|
| filename | Name of the input document |
| format | Detected document format |
| classification | Existing assigned classification |
| assigned_classification | Classification resolved from embedded metadata |
| recommended_classification | Classification recommended through content analysis |
| classification_source | Source of the assigned classification |
| classification_reason | Explanation of the assigned classification |
| content_reason | Explanation of detected content indicators |
| content_findings | Detected information categories and occurrence counts |
| content_analysis_status | Status of document content analysis |
| validation | Classification consistency or review status |
| status | Metadata classification processing status |
| labels | Extracted sensitivity label metadata |
| error_type | Exception type, when available for metadata processing errors |

## 20. Classification Status Codes

| Status | Description |
|---|---|
| LABEL_FOUND | Active sensitivity label successfully resolved |
| NO_ACTIVE_LABEL_FOUND | No active sensitivity label detected |
| LABEL_ID_UNRESOLVED | Active label GUID found but classification name unavailable |
| LABEL_REVIEW_REQUIRED | Conflicting labels or ambiguous label metadata detected |
| PROTECTED_REVIEW_REQUIRED | Protected PDF requires further review |
| LEGACY_OR_PROTECTED_REVIEW_REQUIRED | Legacy Office or potentially protected document detected |
| UNSUPPORTED_FORMAT | Document format is not supported |
| READ_ERROR | Document is unreadable, invalid or exceeds configured limits |

## 21. Validation Status Codes

| Validation status | Description |
|---|---|
| INDICATORS_CONSISTENT | Assigned classification matches the content-based recommendation |
| POTENTIAL_MISMATCH_REVIEW_REQUIRED | Assigned classification differs from the recommended classification |
| REVIEW_REQUIRED | Insufficient, ambiguous or conflicting classification evidence |

A consistent classification result does not certify that the document is free from other sensitive information.

## 22. Content Analysis Status Codes

| Status | Description |
|---|---|
| PARTIAL_RULE_BASED_SCAN | Supported document text was analysed using configured rules |
| NOT_ANALYSED | Content analysis was not performed |
| NO_EXTRACTABLE_TEXT | No readable text was available |
| READ_ERROR | Content extraction or analysis failed |

## 23. Security and Resource Controls

The utility includes the following security and resource controls:

- Local, in-memory document processing.
- No external API or cloud service dependency.
- Secure XML parsing using defusedxml.
- No extraction of ZIP document contents to the filesystem.
- Document format detection based on binary signatures.
- Duplicate metadata entry detection for matching archive paths.
- Protected document identification.
- Configurable document and extraction size limits.
- Sensitive content findings reported as categories and counts.
- Review-required status for ambiguous classification evidence.

### Configured Processing Limits

| Parameter | Default value |
|---|---|
| MAX_FILE | 50 MB |
| MAX_XML | 2 MB |
| MAX_CONTENT | 16 MiB extraction budget |
| Maximum PDF pages | 500 |

The Office content limit applies to selected uncompressed XML parts. The PDF content limit is measured using extracted text character counts.

These limits reduce resource consumption but do not replace production-grade upload security, parser isolation or malware scanning.

## 24. Test Scenarios

| Test scenario | Expected result |
|---|---|
| Confidential-labelled document containing investment budgets | Confidential |
| Internal-labelled document containing release procedures | Internal |
| Internal PII-labelled document containing customer information indicators | Internal PII |
| Internal-labelled document containing PII indicators | Potential mismatch review required |
| Document containing potential credentials | Recommended Restricted |
| Document containing Confidential and Internal PII indicators | Recommended REVIEW_REQUIRED |
| Document without sensitivity metadata | Assigned classification UNKNOWN |
| Document containing an unresolved label GUID | LABEL_ID_UNRESOLVED |
| Document containing conflicting active labels | LABEL_REVIEW_REQUIRED |
| Password-protected PDF | PROTECTED_REVIEW_REQUIRED |
| Unsupported document format | UNSUPPORTED_FORMAT |
| Corrupted or oversized document | READ_ERROR |
| Renamed document with intact sensitivity metadata | Original classification retained |

The sample documents contain synthetic data and simulated sensitivity label metadata for proof-of-concept testing.

## 25. Enterprise Use Cases

### AI Document Upload Governance

Validate document classifications before permitting uploads to enterprise AI platforms and development assistants.

### Data Leakage Prevention

Identify potentially sensitive documents before external sharing or transmission.

### Document Classification Remediation

Scan enterprise document repositories to identify missing or potentially incorrect classifications.

### Application Upload Validation

Integrate classification checks into document management systems, onboarding applications and operational workflows.

### Information Security Compliance

Provide structured classification evidence to support information security reviews and audit processes.

### Engineering Governance

Detect potentially sensitive documents before they are uploaded to source code repositories or collaboration platforms.

These use cases require integration with appropriate enterprise policy and enforcement mechanisms.

## 26. Business Benefits

- Reduced manual document classification review effort.
- Improved visibility into document sensitivity.
- Early identification of potential classification discrepancies.
- Consistent and explainable classification decisions.
- Improved information security awareness.
- Reusable classification capability across enterprise applications.
- Reduced dependency on manual document inspection.
- Support for secure adoption of enterprise AI tools.
- Low infrastructure requirements through local processing.

Actual efficiency gains and risk reduction should be measured during pilot implementation.

## 27. Known Limitations

- Classification metadata may be missing, modified or inaccessible.
- Embedded label authenticity is not independently verified.
- The utility does not integrate with Microsoft Information Protection SDK.
- Encrypted and rights-managed documents are not decrypted.
- OCR is not implemented for scanned documents.
- Content analysis is limited to supported text-bearing document elements.
- Embedded attachments, images and certain document structures may not be analysed.
- Rule-based detection may produce false positives or false negatives.
- Identification number patterns are not independently checksum-validated.
- Semantic and contextual understanding is limited.
- Public classification is not automatically inferred.
- Classification policies are illustrative and require enterprise-specific configuration.
- The utility does not apply, modify or remove document sensitivity labels.
- The utility does not independently enforce access or document sharing restrictions.

This utility is intended as a classification intelligence and validation component, not a standalone authoritative enterprise DLP solution.

## 28. Future Enhancements

- Microsoft Information Protection SDK integration.
- Microsoft Purview enterprise label policy integration.
- Microsoft Presidio integration for advanced PII detection.
- spaCy-based named entity recognition.
- OCR support for scanned documents and images.
- Advanced semantic document classification.
- Classification evidence with page and section references.
- Batch document classification.
- REST API integration.
- Enterprise policy configuration through external JSON or YAML files.
- Classification confidence scoring based on validated detection methods.
- Centralized audit logging.
- Role-based access control.
- Enterprise DLP integration.
- Integration with CI/CD pipelines and source code repositories.
- AI document upload classification gateway.
- Automated classification remediation with human approval.
- Operational dashboards and classification analytics.

## 29. Disclaimer

This utility is a proof-of-concept implementation intended to demonstrate binary stream-based document classification, metadata extraction and explainable content analysis.

It must be validated against approved enterprise information security policies, genuine sensitivity-labelled documents and representative document formats before production deployment.

An UNKNOWN classification, missing label or absence of detected sensitive information must never be interpreted as authorization to distribute a document.

---

**Project:** Document Classification Intelligence Utility

**Version:** 2.0

**Implementation:** Python

**Classification Approach:** Embedded Metadata + Deterministic Content Analysis

**Processing Model:** Local, In-Memory Binary Stream Processing

**External AI Dependency:** None

**Status:** Proof of Concept
