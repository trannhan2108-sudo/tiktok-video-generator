import xml.etree.ElementTree as ET
from datetime import datetime

def parse_invoice_xml(xml_content: str):
    """
    Parses a Vietnam E-Invoice XML and returns a dictionary of relevant fields.
    This is a simplified parser assuming a standard structure (e.g., T-VAN or TCT standard).
    Actual XML structure might vary slightly between providers (Viettel, VNPT, MISA, etc.)
    """
    try:
        root = ET.fromstring(xml_content)
        
        # Helper to find text safely
        def find_text(xpath, default=""):
            node = root.find(xpath)
            return node.text if node is not None else default
            
        # Namespaces are often an issue in XML parsing, stripping them or handling them is needed.
        # For simplicity, we'll try to find by local name or just standard tags if no ns.
        # In robust apps, use a library like 'xmltodict' or handle namespaces properly.
        
        # Generic attempts to find common fields
        # Note: This heavily depends on the XML standard version (Circular 78 vs 32)
        
        # Example for Circular 78 (common tags)
        invoice_data = {
            "invoice_number": find_text(".//SHDon"),
            "symbol": find_text(".//KHHDon"), 
            "date": None,
            "seller_name": find_text(".//NBan/Ten"),
            "seller_tax_code": find_text(".//NBan/MST"),
            "buyer_name": find_text(".//NMua/Ten"),
            "buyer_tax_code": find_text(".//NMua/MST"),
            "total_amount": 0,
            "tax_amount": 0
        }
        
        # Date parsing (TDLap usually YYYY-MM-DD)
        date_str = find_text(".//TDLap")
        if date_str:
            try:
                invoice_data["date"] = datetime.strptime(date_str, "%Y-%m-%d")
            except:
                pass
                
        # Amounts
        try:
            total = find_text(".//TTien/TgTTTBSo") # Tong tien thanh toan bang so
            invoice_data["total_amount"] = int(float(total)) if total else 0
            
            tax = find_text(".//TTien/TgThue") # Tong tien thue
            invoice_data["tax_amount"] = int(float(tax)) if tax else 0
        except:
            pass
            
        return invoice_data

    except Exception as e:
        print(f"XML Parse Error: {e}")
        return None
