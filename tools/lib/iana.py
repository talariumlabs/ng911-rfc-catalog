# Registry parsing stub; will scan IANA XML/CSV and map artifacts→RFCs.
def artifacts_for_rfc(rfc: int) -> dict[str, list[str]]:
    return {"mime_types": [], "sip_headers": [], "xml_elems": [],
            "urns": [], "dhcp_options": [], "dns_labels": []}
