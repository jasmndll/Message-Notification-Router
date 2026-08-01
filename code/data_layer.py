import pandas as pd
import os

class DataLayer:
    def __init__(self, dataset_dir):
        self.dataset_dir = dataset_dir
        
        # Load all CSVs
        self.users_df = pd.read_csv(os.path.join(dataset_dir, 'users.csv'))
        self.groups_df = pd.read_csv(os.path.join(dataset_dir, 'groups.csv'))
        self.group_members_df = pd.read_csv(os.path.join(dataset_dir, 'group_members.csv'))
        self.business_accounts_df = pd.read_csv(os.path.join(dataset_dir, 'business_accounts.csv'))
        self.user_business_history_df = pd.read_csv(os.path.join(dataset_dir, 'user_business_history.csv'))
        self.message_history_df = pd.read_csv(os.path.join(dataset_dir, 'message_history.csv'))
        self.message_events_df = pd.read_csv(os.path.join(dataset_dir, 'message_events.csv'))
        self.images_df = pd.read_csv(os.path.join(dataset_dir, 'images.csv'))
        self.voice_notes_df = pd.read_csv(os.path.join(dataset_dir, 'voice_notes.csv'))
        self.daily_notification_summary_df = pd.read_csv(os.path.join(dataset_dir, 'daily_notification_summary.csv'))
        
        # Set indexes for faster lookup
        self.users = self.users_df.set_index('user_id').to_dict('index')
        self.groups = self.groups_df.set_index('group_id').to_dict('index')
        self.group_members = self.group_members_df.set_index(['group_id', 'user_id']).to_dict('index')
        self.business_accounts = self.business_accounts_df.set_index('business_id').to_dict('index')
        self.user_business_history = self.user_business_history_df.set_index(['user_id', 'business_id']).to_dict('index')
        
        # Merge message history with events
        self.history_merged = pd.merge(self.message_history_df, self.message_events_df, on=['message_id', 'user_id'], how='left')
        
        self.images = self.images_df.set_index('image_id').to_dict('index')
        self.voice_notes = self.voice_notes_df.set_index('voice_note_id').to_dict('index')
        
    def get_context(self, message):
        """
        Returns a rich context dictionary for a given message row.
        """
        context = {
            'message': message.to_dict() if isinstance(message, pd.Series) else message,
            'user': self.users.get(message['user_id'], {}),
            'group': None,
            'group_member': None,
            'business': None,
            'user_business': None,
            'media_path': None,
            'historical_messages': []
        }
        
        if message['conversation_type'] == 'group' and not pd.isna(message['group_id']):
            context['group'] = self.groups.get(message['group_id'], {})
            context['group_member'] = self.group_members.get((message['group_id'], message['user_id']), {})
            
        if message['conversation_type'] == 'business' and not pd.isna(message['business_id']):
            context['business'] = self.business_accounts.get(message['business_id'], {})
            context['user_business'] = self.user_business_history.get((message['user_id'], message['business_id']), {})
            
        if message['media_type'] == 'image' and not pd.isna(message['media_id']):
            img_info = self.images.get(message['media_id'])
            if img_info:
                context['media_path'] = os.path.join(self.dataset_dir, img_info['file_path']).replace('\\', '/')
                
        elif message['media_type'] == 'voice' and not pd.isna(message['media_id']):
            voice_info = self.voice_notes.get(message['media_id'])
            if voice_info:
                context['media_path'] = os.path.join(self.dataset_dir, voice_info['file_path']).replace('\\', '/')
                
        # Get historical messages for this user from this sender (group/business/person)
        if message['conversation_type'] == 'business':
            hist = self.history_merged[(self.history_merged['user_id'] == message['user_id']) & 
                                       (self.history_merged['business_id'] == message['business_id'])]
        elif message['conversation_type'] == 'group':
            hist = self.history_merged[(self.history_merged['user_id'] == message['user_id']) & 
                                       (self.history_merged['group_id'] == message['group_id'])]
        else: # personal
            hist = self.history_merged[(self.history_merged['user_id'] == message['user_id']) & 
                                       (self.history_merged['sender_user_id'] == message['sender_user_id'])]
                                       
        context['historical_messages'] = hist.to_dict('records')
        
        return context
