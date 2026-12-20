"""Built-in sample contract templates for demos and testing."""

NDA_TEMPLATE = """MUTUAL NON-DISCLOSURE AGREEMENT

1. Definitions
"Confidential Information" means all non-public information disclosed by either party.

2. Confidentiality
Each party shall keep Confidential Information confidential and shall not disclose it
to any third party for a period of 3 years from disclosure.

3. Term
This Agreement commences on January 1, 2026 and continues for 2 years.

4. Governing Law
This Agreement is governed by the laws of the State of Delaware.

5. Notices
All written notice must be delivered to the addresses listed above.
"""

SERVICES_TEMPLATE = """MASTER SERVICES AGREEMENT

1. Services and Obligations
The Provider shall provide consulting services. The Client shall provide timely feedback.

2. Payment
The Client shall pay each invoice of $5,000 within 30 days. A late fee of 1.5% per month
applies to overdue amounts.

3. Term and Termination
The initial term is 12 months. Either party may terminate for convenience with
60 days written notice. This Agreement automatically renews for successive terms.

4. Liability
In no event shall either party be liable for consequential damages. Total liability
shall not exceed the fees paid in the prior 6 months.

5. Indemnity
The Provider shall indemnify and hold harmless the Client from third-party claims.

6. Intellectual Property
All intellectual property in the work product shall be assigned to the Client.
Copyright in pre-existing materials remains with the Provider under license.

7. Warranty
The Provider warrants services will be performed professionally. Services are otherwise
provided as is without warranty of merchantability.

8. Confidentiality
Each party shall keep confidential information private and shall not disclose it to
third parties. This non-disclosure duty survives for 3 years after disclosure.

9. Governing Law and Disputes
This Agreement is governed by the laws of England. Any dispute shall be resolved by
binding arbitration.

Signed by both parties.
"""

TEMPLATES = {"nda": NDA_TEMPLATE, "services": SERVICES_TEMPLATE}


def get_template(name):
    key = (name or "").lower()
    if key not in TEMPLATES:
        raise KeyError(f"unknown template '{name}'; choose from {sorted(TEMPLATES)}")
    return TEMPLATES[key]


def list_templates():
    return sorted(TEMPLATES)
