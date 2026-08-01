import pandas as pd

class EvidenceRetriever:
    def __init__(self):
        pass

    def retrieve_evidence(self, context, message_type, signals):
        """
        Retrieves evidence message IDs based on context and message_type.
        """
        hist = context['historical_messages']
        if not hist:
            return "none"
            
        evidence_ids = []
        full_text = signals.get('full_text', '')
        words1 = set(full_text.split())
        
        for h in hist:
            h_text = str(h.get('message_text') or '').lower()
            words2 = set(h_text.split())
            overlap = words1.intersection(words2)
            
            # Simple heuristic: >=2 overlapping words, or same non-null media type
            has_media_match = (
                not pd.isna(context['message'].get('media_type')) and 
                h.get('media_type') == context['message'].get('media_type')
            )
            
            if len(overlap) >= 2 or has_media_match:
                evidence_ids.append(str(h['message_id']))
                
            if len(evidence_ids) >= 3:
                break
                
        if evidence_ids:
            return ";".join(evidence_ids)
        
        return "none"
