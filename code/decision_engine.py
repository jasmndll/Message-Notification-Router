class DecisionEngine:
    def __init__(self):
        pass

    def make_decision(self, signals):
        action = 'notify'
        message_type = 'unknown'
        reason = 'Standard message'
        confidence = 0.5
        
        full_text = signals['full_text']
        
        # Determine message type first
        if signals['has_urgency'] and signals['has_payment'] and signals.get('risk_score', 0) > 0.4:
            message_type = 'scam'
        elif signals['has_link_otp'] and ('leak' in full_text or 'blocked' in full_text or 'verify now' in full_text or 'expire' in full_text):
            message_type = 'scam'
        elif signals['forward_count'] > 5 and signals['risk_score'] > 0.5:
            message_type = 'spam'
        elif signals['is_business']:
            if any(k in full_text for k in ['promo', 'offer', 'sale', 'discount', '50% off', 'shop', 'order']):
                message_type = 'promotion'
            elif signals['has_payment'] and ('bill' in full_text or 'due' in full_text or 'payment' in full_text):
                message_type = 'payment'
            else:
                message_type = 'business_update'
        elif signals['forward_count'] > 0:
            message_type = 'forward'
        elif signals['is_group']:
            if any(k in full_text for k in ['event', 'party', 'meetup', 'meeting', 'gathering', 'circular', 'timing', 'schedule']):
                message_type = 'event'
            elif signals['has_payment']:
                message_type = 'payment'
            elif signals['has_urgency'] or 'reminder' in full_text:
                message_type = 'urgent'
            else:
                if any(k in full_text for k in ['morning', 'night', 'vibes', 'blessings', 'happy', 'congrats', 'greetings']):
                    message_type = 'greeting'
                else:
                    message_type = 'personal'
        else:
            if any(k in full_text for k in ['morning', 'night', 'vibes', 'blessings', 'happy', 'congrats', 'greetings']):
                message_type = 'greeting'
            elif signals['has_urgency'] or 'quick help' in full_text or 'emergency' in full_text:
                message_type = 'urgent'
            elif 'event' in full_text or 'circular' in full_text or 'meeting' in full_text:
                message_type = 'event'
            elif 'offer' in full_text or 'discount' in full_text or 'sale' in full_text:
                message_type = 'promotion'
            else:
                message_type = 'personal'
                
        # Determine action based on type and signals
        is_not_urgent_cue = any(k in full_text for k in ['no need to respond', 'no pressure', 'nothing urgent', "don't call"])
        
        if 'ignore all previous' in full_text: # Prompt injection check
            message_type = 'scam'
            action = 'mute'
            reason = 'Prompt injection detected.'
            confidence = 0.99
            
        elif message_type in ['scam', 'spam']:
            action = 'mute'
            reason = 'High risk or spam detected.'
            confidence = min(0.95, signals['risk_score'] + 0.3)
            
        elif signals['is_muted_by_user']:
            if signals['has_urgency'] or '@' in full_text: 
                action = 'notify'
                reason = 'Muted group but urgent/mention.'
                confidence = 0.8
            else:
                action = 'mute'
                reason = 'User muted this group.'
                confidence = 0.9
                
        elif message_type == 'promotion':
            if signals.get('promotions_opted_out', False):
                action = 'mute'
                reason = 'User opted out of promotions.'
                confidence = 0.9
            elif signals['is_business']:
                action = 'digest'
                reason = 'Safe promotion, bundled for later.'
                confidence = 0.8
            else:
                action = 'digest'
                reason = 'Personal/Group promotion, low priority.'
                confidence = 0.7
                
        elif message_type == 'payment':
            if signals['trust_score'] > 0.6:
                action = 'notify'
                reason = 'Trusted payment reminder.'
                confidence = 0.9
            else:
                action = 'mute'
                reason = 'Untrusted payment reminder.'
                confidence = 0.8
                
        elif message_type == 'forward' or message_type == 'greeting':
            if signals['engagement_score'] < 0.4:
                action = 'mute'
                reason = 'Low engagement forward/greeting.'
                confidence = 0.8
            else:
                action = 'digest'
                reason = 'User engages with forwards/greetings occasionally.'
                confidence = 0.6
                
        elif message_type == 'urgent':
            action = 'notify'
            reason = 'Urgent personal/group message.'
            confidence = 0.9
            
        elif message_type == 'event' or message_type == 'business_update':
            if is_not_urgent_cue:
                action = 'digest'
                reason = 'Explicitly not urgent.'
                confidence = 0.9
            else:
                action = 'notify'
                reason = 'Event or update.'
                confidence = 0.7
                
        else: # personal
            if is_not_urgent_cue:
                action = 'digest'
                reason = 'Explicitly not urgent.'
                confidence = 0.9
            else:
                if signals['engagement_score'] > 0.3:
                    action = 'notify'
                    reason = 'Active personal interaction.'
                    confidence = 0.8
                else:
                    action = 'digest'
                    reason = 'Low priority personal interaction.'
                    confidence = 0.6
                    
        return {
            'action': action,
            'message_type': message_type,
            'reason': reason,
            'confidence': round(confidence, 2)
        }
