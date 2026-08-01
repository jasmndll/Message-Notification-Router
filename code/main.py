import os
import pandas as pd
import sys

# Ensure local imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data_layer import DataLayer
from media_processor import MediaProcessor
from signal_extractor import SignalExtractor
from decision_engine import DecisionEngine
from evidence_retriever import EvidenceRetriever

def main():
    dataset_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'dataset')
    
    print("Loading data...")
    data_layer = DataLayer(dataset_dir)
    media_processor = MediaProcessor()
    signal_extractor = SignalExtractor()
    decision_engine = DecisionEngine()
    evidence_retriever = EvidenceRetriever()
    
    messages_df = pd.read_csv(os.path.join(dataset_dir, 'messages.csv'))
    
    results = []
    
    print(f"Processing {len(messages_df)} messages...")
    for idx, row in messages_df.iterrows():
        # 1. Build context
        context = data_layer.get_context(row)
        
        # 2. Extract media text
        context = media_processor.process_media(context)
        
        # 3. Extract signals
        signals = signal_extractor.extract_signals(context)
        
        # 4. Make decision
        decision = decision_engine.make_decision(signals)
        
        # 5. Retrieve evidence
        evidence_ids = evidence_retriever.retrieve_evidence(context, decision['message_type'], signals)
        
        results.append({
            'message_id': row['message_id'],
            'action': decision['action'],
            'message_type': decision['message_type'],
            'reason': decision['reason'],
            'confidence': decision['confidence'],
            'evidence_message_ids': evidence_ids
        })
        
    output_df = pd.DataFrame(results)
    output_path = os.path.join(dataset_dir, 'output.csv')
    
    # Ensure correct columns order
    columns = ['message_id', 'action', 'message_type', 'reason', 'confidence', 'evidence_message_ids']
    output_df = output_df[columns]
    
    output_df.to_csv(output_path, index=False)
    print(f"Done! Wrote predictions to {output_path}")

if __name__ == "__main__":
    main()
