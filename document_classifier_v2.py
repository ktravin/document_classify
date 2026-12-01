import io
import json
import re
import sys
import zipfile
from pathlib import Path
from defusedxml import ElementTree as ET
import pymupdf

MAX_FILE = 50 * 1024 * 1024
MAX_XML = 2 * 1024 * 1024
# Populate with approved label GUIDs (lowercase) and names.
LABEL_MAP = {}
PATTERN = re.compile(r'MSIP_Label_([0-9a-f-]{36})_(\w+)$', re.I)


def local(name):
    return name.rsplit('}', 1)[-1]


def extract_labels(root, labels):
    def add(key, value):
        match = PATTERN.fullmatch(key)
        if match:
            record = labels.setdefault(match[1].lower(), {})
            record.setdefault(match[2].lower(), set()).add(str(value).strip())

    for node in root.iter():
        attrs = {local(k).lower(): v for k, v in node.attrib.items()}
        if local(node.tag).lower() == 'property':
            add(attrs.get('name', ''), ''.join(node.itertext()))
        add(local(node.tag), node.text or '')
        for key, value in node.attrib.items():
            add(local(key), value)
        if local(node.tag).lower() == 'label' and 'id' in attrs:
            label_id = attrs['id'].strip('{}').lower()
            if re.fullmatch(r'[0-9a-f-]{36}', label_id):
                record = labels.setdefault(label_id, {})
                for key, value in attrs.items():
                    if key != 'id':
                        record.setdefault(key, set()).add(value.strip())


def _read_label(stream, filename='uploaded_document'):
    result = {'filename': filename, 'format': 'UNKNOWN',
              'classification': 'UNKNOWN', 'status': 'READ_ERROR', 'labels': []}
    labels = {}
    try:
        data = stream if isinstance(stream, bytes) else stream.read(MAX_FILE + 1)
        if not data or len(data) > MAX_FILE:
            raise ValueError('Empty file or file exceeds 50 MB')
        if data.startswith(b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1'):
            result.update(format='OLE', status='LEGACY_OR_PROTECTED_REVIEW_REQUIRED')
            return result
        if data.startswith(b'PK\x03\x04'):
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                names = archive.namelist()
                for prefix, fmt in [('word/', 'DOCX'), ('xl/', 'XLSX'), ('ppt/', 'PPTX')]:
                    if any(n.startswith(prefix) for n in names):
                        result['format'] = fmt
                        break
                if result['format'] == 'UNKNOWN' or '[Content_Types].xml' not in names:
                    result['status'] = 'UNSUPPORTED_FORMAT'
                    return result
                for name in names:
                    if name.lower() in ('docprops/custom.xml', 'docmetadata/labelinfo.xml'):
                        if names.count(name) != 1 or archive.getinfo(name).file_size > MAX_XML:
                            raise ValueError('Duplicate or oversized metadata')
                        with archive.open(name) as part:
                            xml = part.read(MAX_XML + 1)
                        if len(xml) > MAX_XML:
                            raise ValueError('Oversized metadata')
                        extract_labels(ET.fromstring(xml), labels)
        elif b'%PDF-' in data[:1024]:
            result['format'] = 'PDF'
            with pymupdf.open(stream=data, filetype='pdf') as doc:
                if doc.needs_pass or doc.is_encrypted:
                    result['status'] = 'PROTECTED_REVIEW_REQUIRED'
                    return result
                xmp = doc.get_xml_metadata()
                if xmp:
                    if len(xmp.encode()) > MAX_XML:
                        raise ValueError('Oversized metadata')
                    extract_labels(ET.fromstring(xmp), labels)
        else:
            result['status'] = 'UNSUPPORTED_FORMAT'
            return result

        active = []
        ambiguous = False
        for label_id, fields in labels.items():
            states = {v.lower() for v in fields.get('enabled', set())}
            names = fields.get('name', set())
            name = LABEL_MAP.get(label_id) or (next(iter(names)) if len(names) == 1 else None)
            state = ('ACTIVE' if states in ({'true'}, {'1'}) else
                     'INACTIVE' if states in ({'false'}, {'0'}) else 'UNKNOWN')
            record = {'label_id': label_id, 'label_name': name, 'state': state,
                      'metadata': {k: sorted(v) for k, v in fields.items()}}
            result['labels'].append(record)
            if state == 'ACTIVE':
                active.append(record)
            if state == 'UNKNOWN' or (state == 'ACTIVE' and len(names) > 1):
                ambiguous = True
        if ambiguous or len(active) > 1:
            result['status'] = 'LABEL_REVIEW_REQUIRED'
        elif not active:
            result['status'] = 'NO_ACTIVE_LABEL_FOUND'
        elif not active[0]['label_name']:
            result['status'] = 'LABEL_ID_UNRESOLVED'
        else:
            result.update(classification=active[0]['label_name'], status='LABEL_FOUND')
    except Exception as exc:
        result.update(classification='UNKNOWN', status='READ_ERROR', error_type=type(exc).__name__)
    return result


# Illustrative policy rules; replace with approved enterprise policy.
RULES = [
    ('Restricted', 'Potential private key or credential', r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|\b(?:password|api[_ -]?key|client[_ -]?secret)\s*[:=]\s*[^\s]{8,}'),
    ('Internal PII', 'Email address patterns', r'\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b'),
    ('Internal PII', 'Potential NRIC or PAN identifiers', r'\b(?:[STFGM]\d{7}[A-Z]|[A-Z]{5}\d{4}[A-Z])\b'),
    ('Internal PII', 'Customer identity or account field headings', r'\bcustomer name\b|\b(?:test ID / account|account number|passport number)\b'),
    ('Confidential', 'Financial planning or investment budget indicators', r'\binvestment (?:plan|scenarios)\b|\bbudget\b|\bfinancial projections\b|\bdraft strategy\b'),
    ('Internal', 'Engineering operations or release planning indicators', r'\brelease (?:bulletin|readiness|schedule)\b|\bregression testing\b|\bpeer review\b|\bchange approval\b'),
]
MAX_CONTENT = 16 * 1024 * 1024


def content_text(data, fmt):
    """Bounded extraction of common text-bearing parts; no disk writes."""
    parts = []
    if fmt == 'PDF':
        with pymupdf.open(stream=data, filetype='pdf') as doc:
            if doc.needs_pass or doc.is_encrypted:
                raise ValueError('Protected PDF')
            if len(doc) > 500:
                raise ValueError('Page limit')
            total = 0
            for page in doc:
                t = page.get_text()
                total += len(t)
                if total > MAX_CONTENT:
                    raise ValueError('Content limit')
                parts.append(t)
    else:
        patterns = {
            'DOCX': r'word/(?:document|header\d+|footer\d+|footnotes|endnotes)\.xml',
            'XLSX': r'xl/(?:sharedStrings|worksheets/sheet\d+)\.xml',
            'PPTX': r'ppt/(?:slides/slide\d+|notesSlides/notesSlide\d+)\.xml',
        }
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            total = 0
            for item in archive.infolist():
                if not re.fullmatch(patterns[fmt], item.filename, re.I):
                    continue
                total += item.file_size
                if total > MAX_CONTENT:
                    raise ValueError('Content limit')
                with archive.open(item) as f:
                    raw = f.read(MAX_CONTENT + 1)
                if len(raw) > item.file_size:
                    raise ValueError('Invalid part size')
                root = ET.fromstring(raw)
                parts.extend(n.text for n in root.iter()
                             if local(n.tag) in ('t', 'v', 'f') and n.text)
    return '\n'.join(parts)


def classify_document(stream, filename='uploaded_document'):
    try:
        data = stream if isinstance(stream, bytes) else stream.read(MAX_FILE + 1)
    except Exception:
        data = b''
    result = _read_label(data, filename)
    assigned = result['classification']
    result.update(assigned_classification=assigned, classification_source='NONE',
                  recommended_classification='UNKNOWN', content_findings=[],
                  content_analysis_status='NOT_ANALYSED', validation='REVIEW_REQUIRED')
    if result['status'] == 'LABEL_FOUND':
        result['classification_source'] = 'EMBEDDED_MSIP_METADATA'
        result['classification_reason'] = ('An active embedded sensitivity label declares ' + assigned +
            '. The original owner\'s rationale and label authenticity are not verified.')
    else:
        result['classification_reason'] = 'Assigned classification could not be resolved: ' + result['status']
    result['content_reason'] = 'Content analysis unavailable.'
    if result['format'] not in ('DOCX', 'XLSX', 'PPTX', 'PDF') or result['status'] in ('READ_ERROR', 'PROTECTED_REVIEW_REQUIRED'):
        return result
    try:
        text = content_text(data, result['format'])
        if not text.strip():
            result['content_analysis_status'] = 'NO_EXTRACTABLE_TEXT'
            return result
        result['content_analysis_status'] = 'PARTIAL_RULE_BASED_SCAN'
        for classification, reason, pattern in RULES:
            count = sum(1 for _ in re.finditer(pattern, text, re.I))
            if count:
                result['content_findings'].append({'classification': classification, 'reason': reason, 'matches': count})
        candidates = {f['classification'] for f in result['content_findings']}
        # Restricted takes precedence; Confidential and Internal PII are distinct categories.
        if 'Restricted' in candidates:
            recommended = 'Restricted'
        elif {'Confidential', 'Internal PII'} <= candidates:
            recommended = 'REVIEW_REQUIRED'
        else:
            recommended = next((c for c in ('Confidential', 'Internal PII', 'Internal') if c in candidates), 'UNKNOWN')
        result['recommended_classification'] = recommended
        result['content_reason'] = '; '.join(f['reason'] for f in result['content_findings']) or 'No configured indicators matched; this does not establish that the document is safe.'
        if assigned != 'UNKNOWN' and recommended not in ('UNKNOWN', 'REVIEW_REQUIRED'):
            result['validation'] = 'INDICATORS_CONSISTENT' if assigned.casefold() == recommended.casefold() else 'POTENTIAL_MISMATCH_REVIEW_REQUIRED'
    except Exception as exc:
        result['content_analysis_status'] = 'READ_ERROR'
        result['content_reason'] = 'Content extraction failed: ' + type(exc).__name__
    return result


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Usage: python document_classifier.py <document_path>')
    path = Path(sys.argv[1])
    with path.open('rb') as stream:
        print(json.dumps(classify_document(stream, path.name), indent=2))
