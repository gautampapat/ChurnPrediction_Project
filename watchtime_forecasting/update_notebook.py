import nbformat

def update_notebook():
    nb_path = 'c:/Users/gauta/Desktop/CapstoneProject/watchtime_forecasting/watch_time_forecasting.ipynb'
    nb = nbformat.read(nb_path, as_version=4)
    
    start_idx = -1
    end_idx = -1
    
    for i, cell in enumerate(nb.cells):
        if cell.cell_type == 'markdown' and '## Feature Engineering & Preprocessing' in cell.source:
            start_idx = i
        if cell.cell_type == 'markdown' and '## Key Bivariate Relationships' in cell.source:
            end_idx = i
            break
            
    if start_idx == -1 or end_idx == -1:
        print("Could not find start or end index.")
        return

    new_cells = []
    
    # Add the markdown header
    new_cells.append(nbformat.v4.new_markdown_cell('## Feature Engineering & Preprocessing Pipeline'))
    
    # Filter bots, separate target
    code_1 = """\
# Remove bot users and separate target
df = df_raw[df_raw['is_bot_like'] == 0].copy()
df.drop(columns=['is_bot_like'], inplace=True)

y = df['watch_time_min']
X = df.drop(columns=['watch_time_min'])
"""
    new_cells.append(nbformat.v4.new_code_cell(code_1))
    
    # Custom transformer
    code_2 = """\
from sklearn.base import BaseEstimator, TransformerMixin
import pandas as pd

class FeatureExtractor(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None):
        return self
        
    def transform(self, X):
        X_out = X.copy()
        
        # Drop not useful columns
        cols_to_drop = ['user_id', 'event_id', 'event_date', 'registration_id', 'days_since_event',
                        'watched_pct', 'engaged_label', 'dropped_at_min']
        X_out = X_out.drop(columns=[c for c in cols_to_drop if c in X_out.columns])
        
        # Connection category
        X_out['connection_quality'] = X_out['connection_quality'].fillna(X_out['connection_quality'].median())
        X_out['connection_category'] = pd.cut(
            X_out['connection_quality'], bins=[0, 0.3, 0.7, 1], labels=[0, 1, 2], include_lowest=True
        ).astype(float)
        X_out = X_out.drop(columns=['connection_quality'])
        
        # Join time category
        X_out['first_join_time_offset'] = X_out['first_join_time_offset'].fillna(-1)
        X_out['join_time_category'] = pd.cut(
            X_out['first_join_time_offset'], bins=[-1, -0.5, 3, 10, 20, 150], labels=[0, 1, 2, 3, 4], include_lowest=True
        ).astype(float)
        X_out = X_out.drop(columns=['first_join_time_offset'])
        
        # Pre-event engagement
        X_out['early_interest'] = X_out['reminder_clicks'] + X_out['email_opens'].fillna(0)
        X_out = X_out.drop(columns=['reminder_clicks', 'email_opens'])
        
        # In-event interaction
        X_out['total_interaction'] = X_out['qna_questions_asked'] + X_out['chat_messages_sent']
        X_out = X_out.drop(columns=['qna_questions_asked', 'chat_messages_sent'])
        
        # Rates
        X_out['activity_per_min'] = X_out['heartbeat_pings'] / (X_out['event_length_min'] + 1)
        X_out['seek_rate'] = X_out['seek_events'] / (X_out['event_length_min'] + 1)
        
        return X_out
"""
    new_cells.append(nbformat.v4.new_code_cell(code_2))

    # Pipeline setup
    code_3 = """\
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import LabelEncoder, OrdinalEncoder

cat_cols = ['event_topic', 'registrant_role', 'timezone', 'user_region', 'device', 'event_day_of_week']

preprocessor = ColumnTransformer(
    transformers=[
        ('cat', Pipeline([
            ('imputer', SimpleImputer(strategy='most_frequent')),
            ('ordinal', OrdinalEncoder())
        ]), cat_cols),
        ('promo_impute', SimpleImputer(strategy='constant', fill_value=0), ['promo_watch_seconds']),
    ],
    remainder='passthrough',
    verbose_feature_names_out=False
)

preprocessor.set_output(transform='pandas')

pipeline = Pipeline([
    ('features', FeatureExtractor()),
    ('preprocessor', preprocessor)
])
"""
    new_cells.append(nbformat.v4.new_code_cell(code_3))
    
    # Run pipeline
    code_4 = """\
X_processed = pipeline.fit_transform(X)

print(\"Shape after pipeline:\", X_processed.shape)
X_processed.head(3)
"""
    new_cells.append(nbformat.v4.new_code_cell(code_4))
    
    # Reconstruct df
    code_5 = """\
# Reconstruct df for the following EDA and correlation plots
df = X_processed.copy()
df['watch_time_min'] = y

# Update X to the new processed dataframe so train_test_split downstream works identically
X = X_processed.copy()
"""
    new_cells.append(nbformat.v4.new_code_cell(code_5))
    
    # Replace the old cells with new cells
    nb.cells = nb.cells[:start_idx] + new_cells + nb.cells[end_idx:]
    
    nbformat.write(nb, nb_path)
    print("Notebook updated successfully.")

update_notebook()
