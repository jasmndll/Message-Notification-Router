import pandas as pd
import re

class SignalExtractor:
    def __init__(self):
        # Keywords for risk/scam detection
        self.urgency_keywords = ['urgent', 'immediate', 'act now', 'emergency', 'asap', 'within 24 hours']
        self.payment_keywords = ['payment', 'transfer', 'money', 'bank', 'account', 'invoice', 'pay', 'rupees', 'rs']
        self.link_otp_keywords = ['http', 'www', 'otp', 'code', 'click here', 'link']

    def extract_signals(self, context):
        message = context['message']
        text = str(message.get('message_text') or '')
        media_text = context.get('media_text', '')
        
        full_text = (text + " " + media_text).lower()
        
        signals = {
            'is_business': message['conversation_type'] == 'business',
            'is_group': message['conversation_type'] == 'group',
            'is_personal': message['conversation_type'] == 'personal',
            'trust_score': self._calculate_trust(context),
            'engagement_score': self._calculate_engagement(context),
            'risk_score': self._calculate_risk(full_text, context),
            'forward_count': message.get('forwarded_count', 0) if not pd.isna(message.get('forwarded_count')) else 0,
            'is_group_admin': False,
            'is_muted_by_user': False,
            'has_urgency': any(k in full_text for k in self.urgency_keywords),
            'has_payment': any(k in full_text for k in self.payment_keywords),
            'has_link_otp': any(k in full_text for k in self.link_otp_keywords),
            'promotions_opted_out': False,
            'full_text': full_text
        }
        
        if context['user_business']:
            if not pd.isna(context['user_business'].get('promotions_opted_out_at')):
                signals['promotions_opted_out'] = True
        
        if signals['is_group'] and context['group_member']:
            signals['is_group_admin'] = context['group_member'].get('role') == 'admin'
            signals['is_muted_by_user'] = context['group_member'].get('group_muted_by_user', False)
            
        return signals

    def _calculate_trust(self, context):
        trust = 0.5
        if context['business']:
            biz = context['business']
            if biz.get('verified'):
                trust += 0.3
            if biz.get('official_domain') == biz.get('domain_used_by_sender'):
                trust += 0.2
            else:
                trust -= 0.4
            reports = biz.get('user_reports_30d', 0)
            if reports > 10:
                trust -= 0.5
            elif reports > 0:
                trust -= 0.2
        return max(0.0, min(1.0, trust))

    def _calculate_engagement(self, context):
        engagement = 0.5
        user = context['user']
        if user:
            # Baseline from user
            opened = user.get('messages_opened_30d', 0)
            replied = user.get('messages_replied_30d', 0)
            engagement += min(0.2, (opened + replied * 2) / 100)
            
        if context['user_business']:
            ub = context['user_business']
            if ub.get('allows_promotions'):
                engagement += 0.2
            if not pd.isna(ub.get('promotions_opted_out_at')):
                engagement -= 0.4
                
        # Historical interactions
        hist = context['historical_messages']
        if hist:
            opened_past = sum(1 for h in hist if h.get('message_opened') == True)
            replied_past = sum(1 for h in hist if h.get('message_replied') == True)
            muted_past = sum(1 for h in hist if h.get('muted_after_message') == True)
            reported_past = sum(1 for h in hist if h.get('message_reported') == True)
            
            engagement += min(0.3, (opened_past + replied_past * 2) / 10)
            engagement -= min(0.5, (muted_past + reported_past * 2) / 5)
            
        return max(0.0, min(1.0, engagement))

    def _calculate_risk(self, text, context):
        risk = 0.0
        # Simple risk heuristics
        if any(k in text for k in self.urgency_keywords):
            risk += 0.3
        if any(k in text for k in self.payment_keywords):
            risk += 0.3
        if any(k in text for k in self.link_otp_keywords):
            risk += 0.2
            
        if context['business']:
            biz = context['business']
            if str(biz.get('official_domain')) != str(biz.get('domain_used_by_sender')):
                risk += 0.4
            if not biz.get('verified'):
                risk += 0.1
                
        return min(1.0, risk)
