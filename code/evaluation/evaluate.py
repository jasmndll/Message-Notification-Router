import os
import pandas as pd
import sys

# Ensure local imports work
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_layer import DataLayer
from media_processor import MediaProcessor
from signal_extractor import SignalExtractor
from decision_engine import DecisionEngine
from evidence_retriever import EvidenceRetriever

def main():
    dataset_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'dataset')
    sample_path = os.path.join(dataset_dir, 'sample_messages.csv')
    
    if not os.path.exists(sample_path):
        print("sample_messages.csv not found!")
        sys.exit(1)
        
    print("Loading data...")
    data_layer = DataLayer(dataset_dir)
    media_processor = MediaProcessor()
    signal_extractor = SignalExtractor()
    decision_engine = DecisionEngine()
    evidence_retriever = EvidenceRetriever()
    
    sample_df = pd.read_csv(sample_path)
    
    results = []
    
    print(f"Evaluating on {len(sample_df)} sample messages...")
    action_correct = 0
    type_correct = 0
    
    for idx, row in sample_df.iterrows():
        # Build context
        context = data_layer.get_context(row)
        context = media_processor.process_media(context)
        signals = signal_extractor.extract_signals(context)
        decision = decision_engine.make_decision(signals)
        
        true_action = row.get('action')
        true_type = row.get('message_type')
        pred_action = decision['action']
        pred_type = decision['message_type']
        
        if true_action == pred_action:
            action_correct += 1
        if true_type == pred_type:
            type_correct += 1
            
        results.append({
            'message_id': row['message_id'],
            'action_true': true_action,
            'action_pred': pred_action,
            'type_true': true_type,
            'type_pred': pred_type,
            'reason': decision['reason']
        })
        
    total = len(sample_df)
    
    print(f"--- Evaluation on {total} sample messages ---")
    print(f"Action Accuracy: {action_correct}/{total} ({action_correct/total:.1%})")
    print(f"Type Accuracy:   {type_correct}/{total} ({type_correct/total:.1%})")
    
    print("\nMismatches:")
    for res in results:
        if res['action_true'] != res['action_pred'] or res['type_true'] != res['type_pred']:
            print(f"ID {res['message_id']}:")
            if res['action_true'] != res['action_pred']:
                print(f"  Action: Expected '{res['action_true']}', got '{res['action_pred']}'")
            if res['type_true'] != res['type_pred']:
                print(f"  Type:   Expected '{res['type_true']}', got '{res['type_pred']}'")
            print(f"  Reason Given: {res['reason']}")

if __name__ == "__main__":
    main()
