"""Medical Document Processing ML Module.

This module handles text extraction, organization, and summarization of medical documents.
IMPORTANT: This is a demonstration implementation. All AI outputs require clinical verification.
"""
import logging
import re
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from pathlib import Path
import hashlib

logger = logging.getLogger(__name__)


@dataclass
class ExtractedText:
    """Extracted text from a document."""
    text: str
    pages: List[Dict[str, Any]]
    metadata: Dict[str, Any]
    extraction_method: str
    confidence: float
    extracted_at: datetime


@dataclass
class DocumentStructure:
    """Structured information extracted from a medical document."""
    document_type: str
    patient_info: Dict[str, Any]
    provider_info: Dict[str, Any]
    encounter_info: Dict[str, Any]
    clinical_findings: List[Dict[str, Any]]
    diagnoses: List[Dict[str, Any]]
    medications: List[Dict[str, Any]]
    lab_results: List[Dict[str, Any]]
    procedures: List[Dict[str, Any]]
    vitals: List[Dict[str, Any]]
    notes: List[str]


@dataclass
class DocumentSummary:
    """Summary of a medical document."""
    summary_text: str
    key_findings: List[str]
    critical_values: List[Dict[str, Any]]
    follow_up_required: bool
    follow_up_details: Optional[str]
    confidence: float
    model_version: str
    disclaimer: str
    generated_at: datetime


class DocumentProcessor:
    """Processes medical documents for text extraction and summarization."""

    MODEL_VERSION = "1.0.0"
    SUPPORTED_MIME_TYPES = [
        "application/pdf",
        "image/jpeg",
        "image/png",
        "image/tiff",
        "application/dicom",
    ]

    # Medical section patterns
    SECTION_PATTERNS = {
        "patient_info": [
            r"(?i)patient\s*(?:name|info|demographics?)[:]\s*(.+?)(?:\n\n|\n[A-Z])",
            r"(?i)(?:name|dob|date of birth|age|gender|sex)[:]\s*(.+?)(?:\n|$)",
        ],
        "provider_info": [
            r"(?i)(?:provider|physician|doctor|attending)[:]\s*(.+?)(?:\n\n|\n[A-Z])",
            r"(?i)(?:facility|hospital|clinic)[:]\s*(.+?)(?:\n|$)",
        ],
        "encounter_info": [
            r"(?i)(?:date of service|admission date|discharge date|encounter date)[:]\s*(.+?)(?:\n|$)",
            r"(?i)(?:chief complaint|reason for visit|presenting complaint)[:]\s*(.+?)(?:\n\n|\n[A-Z])",
        ],
        "diagnoses": [
            r"(?i)(?:diagnos(?:is|es)|impression|assessment)[:]\s*(.+?)(?:\n\n|\n[A-Z])",
            r"(?i)(?:icd[- ]?10|diagnosis code)[:]\s*(.+?)(?:\n|$)",
        ],
        "medications": [
            r"(?i)(?:medication|prescription|drug|rx)[:]\s*(.+?)(?:\n\n|\n[A-Z])",
            r"(?i)(?:current medications?|med list)[:]\s*(.+?)(?:\n\n|\n[A-Z])",
        ],
        "lab_results": [
            r"(?i)(?:lab(?:oratory)?\s*results?|blood work|lab values)[:]\s*(.+?)(?:\n\n|\n[A-Z])",
            r"(?i)(?:test|result|value|reference range)[:]\s*(.+?)(?:\n|$)",
        ],
        "vitals": [
            r"(?i)(?:vital\s*signs?|vitals)[:]\s*(.+?)(?:\n\n|\n[A-Z])",
            r"(?i)(?:bp|blood pressure|hr|heart rate|temp|temperature|rr|resp|o2|spo2)[:]\s*(.+?)(?:\n|$)",
        ],
        "procedures": [
            r"(?i)(?:procedure|surgery|operation)[:]\s*(.+?)(?:\n\n|\n[A-Z])",
        ],
        "notes": [
            r"(?i)(?:notes?|comments?|remarks?)[:]\s*(.+?)(?:\n\n|\n[A-Z])",
            r"(?i)(?:plan|follow.?up|recommendations?)[:]\s*(.+?)(?:\n\n|\n[A-Z])",
        ],
    }

    # Critical value patterns
    CRITICAL_PATTERNS = {
        "glucose": [(70, 400), "mg/dL"],  # (low, high)
        "potassium": [(2.5, 6.5), "mEq/L"],
        "sodium": [(120, 160), "mEq/L"],
        "creatinine": [(0.5, 5.0), "mg/dL"],
        "troponin": [(0, 0.04), "ng/mL"],
        "hemoglobin": [(7, 18), "g/dL"],
        "wbc": [(2, 30), "K/uL"],
        "platelets": [(50, 450), "K/uL"],
        "inr": [(0.8, 5.0), ""],
        "ph": [(7.2, 7.6), ""],
        "pco2": [(20, 60), "mmHg"],
        "po2": [(60, 100), "mmHg"],
    }

    def __init__(self):
        self.extraction_cache = {}

    def extract_text(
        self,
        file_path: str,
        mime_type: str
    ) -> ExtractedText:
        """Extract text from a document file.

        Args:
            file_path: Path to the document file
            mime_type: MIME type of the file

        Returns:
            ExtractedText with extracted content and metadata
        """
        if mime_type == "application/pdf":
            return self._extract_from_pdf(file_path)
        elif mime_type in ["image/jpeg", "image/png", "image/tiff"]:
            return self._extract_from_image(file_path)
        elif mime_type == "application/dicom":
            return self._extract_from_dicom(file_path)
        else:
            raise ValueError(f"Unsupported MIME type: {mime_type}")

    def _extract_from_pdf(self, file_path: str) -> ExtractedText:
        """Extract text from PDF using pdfplumber."""
        try:
            import pdfplumber

            pages = []
            full_text = []

            with pdfplumber.open(file_path) as pdf:
                for i, page in enumerate(pdf.pages):
                    text = page.extract_text() or ""
                    tables = page.extract_tables()

                    page_data = {
                        "page_number": i + 1,
                        "text": text,
                        "tables": tables,
                        "char_count": len(text),
                    }
                    pages.append(page_data)
                    full_text.append(text)

            metadata = {
                "page_count": len(pdf.pages),
                "file_size": Path(file_path).stat().st_size,
            }

            return ExtractedText(
                text="\n\n".join(full_text),
                pages=pages,
                metadata=metadata,
                extraction_method="pdfplumber",
                confidence=0.9,
                extracted_at=datetime.now(timezone.utc),
            )

        except Exception as e:
            logger.error(f"PDF extraction failed: {e}")
            return ExtractedText(
                text="",
                pages=[],
                metadata={"error": str(e)},
                extraction_method="pdfplumber",
                confidence=0.0,
                extracted_at=datetime.now(timezone.utc),
            )

    def _extract_from_image(self, file_path: str) -> ExtractedText:
        """Extract text from image using OCR (pytesseract)."""
        try:
            import pytesseract
            from PIL import Image

            image = Image.open(file_path)
            text = pytesseract.image_to_string(image)

            # Get OCR confidence data
            data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            confidences = [c for c in data['conf'] if c > 0]
            avg_confidence = sum(confidences) / len(confidences) / 100 if confidences else 0.5

            metadata = {
                "image_size": image.size,
                "image_mode": image.mode,
                "file_size": Path(file_path).stat().st_size,
            }

            return ExtractedText(
                text=text,
                pages=[{"page_number": 1, "text": text, "tables": []}],
                metadata=metadata,
                extraction_method="pytesseract",
                confidence=avg_confidence,
                extracted_at=datetime.now(timezone.utc),
            )

        except Exception as e:
            logger.error(f"Image OCR extraction failed: {e}")
            return ExtractedText(
                text="",
                pages=[],
                metadata={"error": str(e)},
                extraction_method="pytesseract",
                confidence=0.0,
                extracted_at=datetime.now(timezone.utc),
            )

    def _extract_from_dicom(self, file_path: str) -> ExtractedText:
        """Extract metadata from DICOM files."""
        try:
            import pydicom

            ds = pydicom.dcmread(file_path)

            # Extract relevant metadata
            metadata = {
                "patient_name": str(getattr(ds, "PatientName", "")),
                "patient_id": str(getattr(ds, "PatientID", "")),
                "patient_birth_date": str(getattr(ds, "PatientBirthDate", "")),
                "patient_sex": str(getattr(ds, "PatientSex", "")),
                "study_date": str(getattr(ds, "StudyDate", "")),
                "study_time": str(getattr(ds, "StudyTime", "")),
                "modality": str(getattr(ds, "Modality", "")),
                "study_description": str(getattr(ds, "StudyDescription", "")),
                "series_description": str(getattr(ds, "SeriesDescription", "")),
                "institution_name": str(getattr(ds, "InstitutionName", "")),
                "referring_physician": str(getattr(ds, "ReferringPhysicianName", "")),
                "file_size": Path(file_path).stat().st_size,
            }

            # Create structured text from metadata
            text_parts = []
            for key, value in metadata.items():
                if value and key != "file_size":
                    text_parts.append(f"{key.replace('_', ' ').title()}: {value}")

            return ExtractedText(
                text="\n".join(text_parts),
                pages=[{"page_number": 1, "text": "\n".join(text_parts), "tables": []}],
                metadata=metadata,
                extraction_method="pydicom",
                confidence=1.0,
                extracted_at=datetime.now(timezone.utc),
            )

        except Exception as e:
            logger.error(f"DICOM extraction failed: {e}")
            return ExtractedText(
                text="",
                pages=[],
                metadata={"error": str(e)},
                extraction_method="pydicom",
                confidence=0.0,
                extracted_at=datetime.now(timezone.utc),
            )

    def structure_document(self, extracted_text: ExtractedText) -> DocumentStructure:
        """Structure extracted text into medical document components.

        Args:
            extracted_text: Text extracted from document

        Returns:
            DocumentStructure with organized medical information
        """
        text = extracted_text.text

        structure = DocumentStructure(
            document_type=self._classify_document_type(text),
            patient_info=self._extract_patient_info(text),
            provider_info=self._extract_provider_info(text),
            encounter_info=self._extract_encounter_info(text),
            clinical_findings=self._extract_clinical_findings(text),
            diagnoses=self._extract_diagnoses(text),
            medications=self._extract_medications(text),
            lab_results=self._extract_lab_results(text),
            procedures=self._extract_procedures(text),
            vitals=self._extract_vitals(text),
            notes=self._extract_notes(text),
        )

        return structure

    def _classify_document_type(self, text: str) -> str:
        """Classify document type based on content."""
        text_lower = text.lower()

        type_keywords = {
            "lab_result": ["lab result", "laboratory", "blood work", "test result", "specimen"],
            "imaging_report": ["radiology", "x-ray", "ct scan", "mri", "ultrasound", "imaging", "radiograph"],
            "discharge_summary": ["discharge summary", "discharged", "discharge diagnosis", "follow up"],
            "referral_letter": ["referral", "referred to", "referring physician", "consultation request"],
            "prescription": ["prescription", "rx", "medication order", "dispense"],
            "clinical_note": ["progress note", "clinical note", "soap note", "encounter note"],
            "consent_form": ["consent", "informed consent", "authorization"],
            "vaccination_record": ["vaccination", "immunization", "vaccine"],
        }

        scores = {}
        for doc_type, keywords in type_keywords.items():
            score = sum(1 for kw in keywords if kw in text_lower)
            if score > 0:
                scores[doc_type] = score

        if scores:
            return max(scores, key=scores.get)
        return "other"

    def _extract_patient_info(self, text: str) -> Dict[str, Any]:
        """Extract patient demographic information."""
        info = {}

        # Name patterns
        name_patterns = [
            r"(?i)patient\s*name[:]\s*(.+?)(?:\n|$)",
            r"(?i)name[:]\s*(.+?)(?:\n|$)",
        ]
        for pattern in name_patterns:
            match = re.search(pattern, text)
            if match:
                info["name"] = match.group(1).strip()
                break

        # DOB patterns
        dob_patterns = [
            r"(?i)(?:dob|date of birth)[:]\s*(.+?)(?:\n|$)",
            r"(?i)born[:]\s*(.+?)(?:\n|$)",
        ]
        for pattern in dob_patterns:
            match = re.search(pattern, text)
            if match:
                info["date_of_birth"] = match.group(1).strip()
                break

        # Age
        age_match = re.search(r"(?i)age[:]\s*(\d+)", text)
        if age_match:
            info["age"] = int(age_match.group(1))

        # Gender
        gender_match = re.search(r"(?i)(?:gender|sex)[:]\s*(.+?)(?:\n|$)", text)
        if gender_match:
            info["gender"] = gender_match.group(1).strip()

        # MRN
        mrn_match = re.search(r"(?i)(?:mrn|medical record #|patient #)[:]\s*(.+?)(?:\n|$)", text)
        if mrn_match:
            info["mrn"] = mrn_match.group(1).strip()

        return info

    def _extract_provider_info(self, text: str) -> Dict[str, Any]:
        """Extract provider/facility information."""
        info = {}

        provider_patterns = [
            r"(?i)(?:provider|physician|doctor|attending)[:]\s*(.+?)(?:\n|$)",
            r"(?i)(?:facility|hospital|clinic)[:]\s*(.+?)(?:\n|$)",
        ]
        for pattern in provider_patterns:
            match = re.search(pattern, text)
            if match:
                info["provider"] = match.group(1).strip()
                break

        # NPI
        npi_match = re.search(r"(?i)npi[:]\s*(\d{10})", text)
        if npi_match:
            info["npi"] = npi_match.group(1)

        return info

    def _extract_encounter_info(self, text: str) -> Dict[str, Any]:
        """Extract encounter/visit information."""
        info = {}

        # Date patterns
        date_patterns = [
            r"(?i)(?:date of service|admission date|discharge date|encounter date|visit date)[:]\s*(.+?)(?:\n|$)",
            r"(?i)date[:]\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
        ]
        for pattern in date_patterns:
            match = re.search(pattern, text)
            if match:
                info["date"] = match.group(1).strip()
                break

        # Chief complaint
        cc_match = re.search(r"(?i)chief complaint[:]\s*(.+?)(?:\n\n|\n[A-Z])", text)
        if cc_match:
            info["chief_complaint"] = cc_match.group(1).strip()

        return info

    def _extract_clinical_findings(self, text: str) -> List[Dict[str, Any]]:
        """Extract clinical findings."""
        findings = []

        # Look for physical exam findings
        pe_section = self._extract_section(text, "physical exam")
        if pe_section:
            findings.append({
                "type": "physical_exam",
                "content": pe_section,
            })

        # Look for review of systems
        ros_section = self._extract_section(text, "review of systems")
        if ros_section:
            findings.append({
                "type": "review_of_systems",
                "content": ros_section,
            })

        return findings

    def _extract_diagnoses(self, text: str) -> List[Dict[str, Any]]:
        """Extract diagnoses with ICD-10 codes."""
        diagnoses = []

        # ICD-10 pattern
        icd_pattern = r"([A-TV-Z][0-9][0-9AB](?:\.[0-9A-TV-Z]{1,4})?)"
        icd_matches = re.findall(icd_pattern, text)

        # Diagnosis section
        diag_section = self._extract_section(text, "diagnosis")
        if diag_section:
            # Try to extract individual diagnoses
            lines = diag_section.split('\n')
            for line in lines:
                line = line.strip()
                if line and (line[0].isdigit() or line[0] in '•-*'):
                    diagnoses.append({
                        "description": line.lstrip('0123456789.•-* ').strip(),
                        "icd10_codes": re.findall(icd_pattern, line),
                    })

        # Add any ICD codes found
        for code in icd_matches:
            if not any(d.get("icd10_codes") and code in d["icd10_codes"] for d in diagnoses):
                diagnoses.append({
                    "description": "",
                    "icd10_codes": [code],
                })

        return diagnoses

    def _extract_medications(self, text: str) -> List[Dict[str, Any]]:
        """Extract medications."""
        medications = []

        med_section = self._extract_section(text, "medications")
        if med_section:
            # Common medication patterns
            lines = med_section.split('\n')
            for line in lines:
                line = line.strip()
                if not line:
                    continue

                # Try to parse medication line
                med = self._parse_medication_line(line)
                if med:
                    medications.append(med)

        return medications

    def _parse_medication_line(self, line: str) -> Optional[Dict[str, Any]]:
        """Parse a single medication line."""
        # Pattern: Drug Name Strength Form Dose Frequency
        pattern = r"^(.+?)\s+(\d+(?:\.\d+)?\s*(?:mg|mcg|g|ml|units?))\s+(\w+)?\s*(.*)$"
        match = re.match(pattern, line, re.IGNORECASE)

        if match:
            return {
                "name": match.group(1).strip(),
                "strength": match.group(2).strip(),
                "form": match.group(3) or "",
                "instructions": match.group(4).strip(),
            }

        # Fallback: just return the line
        return {
            "name": line,
            "raw": line,
        }

    def _extract_lab_results(self, text: str) -> List[Dict[str, Any]]:
        """Extract lab results with values and reference ranges."""
        labs = []

        lab_section = self._extract_section(text, "lab_results")
        if lab_section:
            # Pattern: Test Name Value Unit Reference Range
            pattern = r"([A-Za-z\s]+)\s+(\d+(?:\.\d+)?)\s*(\w+)?\s*([\d\.\-\s<>]+)?"
            for match in re.finditer(pattern, lab_section):
                labs.append({
                    "test_name": match.group(1).strip(),
                    "value": match.group(2),
                    "unit": match.group(3) or "",
                    "reference_range": match.group(4).strip() if match.group(4) else "",
                })

        return labs

    def _extract_procedures(self, text: str) -> List[Dict[str, Any]]:
        """Extract procedures."""
        procedures = []

        proc_section = self._extract_section(text, "procedures")
        if proc_section:
            lines = proc_section.split('\n')
            for line in lines:
                line = line.strip()
                if line:
                    procedures.append({
                        "description": line,
                    })

        return procedures

    def _extract_vitals(self, text: str) -> List[Dict[str, Any]]:
        """Extract vital signs."""
        vitals = []

        vitals_section = self._extract_section(text, "vitals")
        if vitals_section:
            # Common vital sign patterns
            patterns = {
                "blood_pressure": r"(?:bp|blood pressure)[:]\s*(\d+/\d+)",
                "heart_rate": r"(?:hr|heart rate|pulse)[:]\s*(\d+)",
                "temperature": r"(?:temp|temperature)[:]\s*([\d\.]+)",
                "respiratory_rate": r"(?:rr|resp|respiratory rate)[:]\s*(\d+)",
                "oxygen_saturation": r"(?:spo2|o2|oxygen)[:]\s*(\d+)%?",
            }

            vital_data = {}
            for key, pattern in patterns.items():
                match = re.search(pattern, vitals_section, re.IGNORECASE)
                if match:
                    vital_data[key] = match.group(1)

            if vital_data:
                vitals.append(vital_data)

        return vitals

    def _extract_notes(self, text: str) -> List[str]:
        """Extract clinical notes."""
        notes = []

        notes_section = self._extract_section(text, "notes")
        if notes_section:
            lines = notes_section.split('\n')
            for line in lines:
                line = line.strip()
                if line and len(line) > 10:
                    notes.append(line)

        return notes

    def _extract_section(self, text: str, section_name: str) -> Optional[str]:
        """Extract a section by name using patterns."""
        patterns = self.SECTION_PATTERNS.get(section_name, [])
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if match:
                return match.group(1).strip()
        return None

    def summarize_document(
        self,
        structure: DocumentStructure,
        extracted_text: ExtractedText
    ) -> DocumentSummary:
        """Generate a clinical summary of the document.

        Args:
            structure: Structured document information
            extracted_text: Original extracted text

        Returns:
            DocumentSummary with key findings and recommendations
        """
        # Build summary parts
        summary_parts = []
        key_findings = []
        critical_values = []

        # Document type
        summary_parts.append(f"Document Type: {structure.document_type.replace('_', ' ').title()}")

        # Patient info
        if structure.patient_info.get("name"):
            summary_parts.append(f"Patient: {structure.patient_info['name']}")

        # Encounter info
        if structure.encounter_info.get("date"):
            summary_parts.append(f"Date: {structure.encounter_info['date']}")
        if structure.encounter_info.get("chief_complaint"):
            summary_parts.append(f"Chief Complaint: {structure.encounter_info['chief_complaint']}")

        # Diagnoses
        if structure.diagnoses:
            diag_texts = []
            for d in structure.diagnoses:
                if d.get("description"):
                    diag_texts.append(d["description"])
                if d.get("icd10_codes"):
                    diag_texts.append(f"ICD-10: {', '.join(d['icd10_codes'])}")
            if diag_texts:
                summary_parts.append(f"Diagnoses: {'; '.join(diag_texts)}")
                key_findings.extend(diag_texts)

        # Medications
        if structure.medications:
            med_names = [m.get("name", "") for m in structure.medications if m.get("name")]
            if med_names:
                summary_parts.append(f"Medications: {', '.join(med_names[:5])}")
                if len(med_names) > 5:
                    summary_parts[-1] += f" and {len(med_names) - 5} more"

        # Lab results - check for critical values
        for lab in structure.lab_results:
            critical = self._check_critical_value(lab)
            if critical:
                critical_values.append(critical)

        # Follow-up
        follow_up_required = False
        follow_up_details = None
        for note in structure.notes:
            if any(kw in note.lower() for kw in ["follow up", "follow-up", "return", "recheck"]):
                follow_up_required = True
                follow_up_details = note
                break

        # Generate summary text
        summary_text = "\n".join(summary_parts)

        # Key findings from notes and findings
        for finding in structure.clinical_findings:
            if finding.get("content"):
                key_findings.append(finding["content"][:200])

        for note in structure.notes:
            if any(kw in note.lower() for kw in ["significant", "abnormal", "elevated", "decreased", "critical"]):
                key_findings.append(note[:200])

        # Confidence based on extraction quality
        confidence = extracted_text.confidence

        return DocumentSummary(
            summary_text=summary_text,
            key_findings=key_findings[:10],  # Limit to 10
            critical_values=critical_values,
            follow_up_required=follow_up_required,
            follow_up_details=follow_up_details,
            confidence=confidence,
            model_version=self.MODEL_VERSION,
            disclaimer=("This summary is generated by AI for informational purposes only. "
                       "It must be verified by a qualified healthcare professional before "
                       "any clinical decisions are made. The AI may miss or misinterpret "
                       "information. Always refer to the original document."),
            generated_at=datetime.now(timezone.utc),
        )

    def _check_critical_value(self, lab: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Check if a lab value is critical."""
        test_name = lab.get("test_name", "").lower().strip()
        value_str = lab.get("value", "")

        try:
            value = float(value_str)
        except (ValueError, TypeError):
            return None

        # Check against known critical ranges
        for key, (low, high), unit in [
            (k, v[0], v[1]) for k, v in self.CRITICAL_PATTERNS.items()
        ]:
            if key in test_name:
                unit_match = unit.lower() in lab.get("unit", "").lower() if unit else True
                if unit_match and (value < low or value > high):
                    return {
                        "test": lab.get("test_name"),
                        "value": value,
                        "unit": lab.get("unit"),
                        "reference_range": lab.get("reference_range"),
                        "critical_threshold": f"{low}-{high} {unit}",
                        "severity": "critical" if (value < low * 0.8 or value > high * 1.2) else "alert",
                    }

        return None


# Global instance
document_processor = DocumentProcessor()