from dataclasses import dataclass
from typing import Optional

@dataclass
class Document:
    """
    Represents a full legal document we run PII extraction on.
    """
    id: str
    text: str


@dataclass
class Entity:
    """
    Represents a single PII entity (gold or predicted).
    """
    doc_id: str
    type: str         
    text: str
    start: Optional[int] = None
    end: Optional[int] = None
    placeholder: Optional[str] = None

    def span(self):
        return (self.start, self.end)


DEFAULT_ENTITY_TYPE = "OTHER"


def normalize_entity_type(raw_label: str) -> str:
    """
    Map raw labels from Test tags.docx or model output
    into a clean, canonical type.

    Examples from your data:
      - "Name"
      - "Na   me"
      - "Company_Name"
      - "Bank_Informarion"
      - "Bank_Information"
      - "Date_of_Birth"
      - "Phone_Number"
      - "Passport_Number"
      etc.
    """
    if not raw_label:
        return DEFAULT_ENTITY_TYPE

    # Remove underscores + spaces, uppercase for robust matching
    canon = "".join(raw_label.replace("_", "").split()).upper()

    mapping = {
        "NAME": "NAME",
        "COMPANYNAME": "COMPANY_NAME",
        "ADDRESS": "ADDRESS",
        "EMAILADDRESS": "EMAIL_ADDRESS",
        "PHONENUMBER": "PHONE_NUMBER",
        "DATEOFBIRTH": "DATE",
        "DATE": "DATE",
        "IDNUMBER": "ID_NUMBER",
        "PPSNUMBER": "PPS_NUMBER",
        "PASSPORTNUMBER": "PASSPORT_NUMBER",
        "LICENSENUMBER": "LICENSE_NUMBER",
        "BANKINFORMATION": "BANK_INFORMATION",
        "BANKINFORMARION": "BANK_INFORMATION",  # typo in gold tags
        "REFERENCENUMBER": "REFERENCE_NUMBER",
    }

    return mapping.get(canon, DEFAULT_ENTITY_TYPE)
